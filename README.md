# AI-Powered Customer Support Automation

> A local-first, multi-agent customer support workflow built with LangGraph, Ollama, retrieval-augmented generation (RAG), FAISS, and SQLite.

This project demonstrates how an incoming support request can be classified, enriched with company knowledge, routed to a specialist agent, reviewed for risk, approved by a human when necessary, and stored for future conversation recall.

The system is designed as a terminal demonstration rather than a production web service. Customer prompts, model calls, vector search, approval, and memory all run from one Python process.

## Highlights

- Five intent paths: Sales, Technical Support, Billing, Account, and Memory Recall
- Local LLM inference through Ollama and `qwen2.5`
- RAG over a plain-text company knowledge base
- FAISS semantic search with Hugging Face embeddings
- Human approval for refunds, cancellations, account closure, and escalations
- Supervisor review before a response becomes final
- SQLite conversation memory keyed by customer ID
- Offline keyword fallbacks when Ollama is unavailable
- Automated unit tests and GitHub Actions CI

## System architecture

```mermaid
flowchart TD
    U["Customer query"] --> CLI["Python CLI · main.py"]
    CLI --> IC["Intent classifier"]
    IC -->|"memory recall"| MR["SQLite memory recall"]
    IC -->|"sales · technical · billing · account"| RAG["RAG retriever"]
    KB[("Knowledge-base text files")] --> EMB["Hugging Face embeddings"]
    EMB --> VDB[("FAISS vector index")]
    VDB --> RAG
    RAG --> ROUTER{"Department router"}
    ROUTER --> SA["Sales agent"]
    ROUTER --> TA["Technical agent"]
    ROUTER --> BA["Billing agent"]
    ROUTER --> AA["Account agent"]
    SA --> RISK{"High-risk request?"}
    TA --> RISK
    BA --> RISK
    AA --> RISK
    RISK -->|"yes"| HITL["Human approval"]
    RISK -->|"no"| SUP["Supervisor review"]
    HITL -->|"approved"| SUP
    HITL -->|"rejected"| STORE["Store final interaction"]
    SUP --> STORE
    MR --> STORE
    STORE --> DB[("SQLite conversation memory")]
    STORE --> OUT["Final customer response"]
```

## Local network architecture

The application does not expose a public port. Its only required runtime network connection is the loopback HTTP call from LangChain to Ollama.

```mermaid
flowchart LR
    subgraph HOST["Developer workstation"]
        USER["Terminal user"]
        subgraph APP["Python application process"]
            GRAPH["LangGraph workflow"]
            RETRIEVER["FAISS retriever"]
            MEMORY["SQLite client"]
        end
        OLLAMA["Ollama server<br/>localhost:11434"]
        MODEL[("qwen2.5 model")]
        FILES[("knowledge_base/<br/>faiss_index/<br/>memory/")]
        USER --> GRAPH
        GRAPH -->|"HTTP on loopback"| OLLAMA
        OLLAMA --> MODEL
        GRAPH --> RETRIEVER
        RETRIEVER --> FILES
        MEMORY --> FILES
        GRAPH --> MEMORY
    end
    HF["Hugging Face model registry"]
    RETRIEVER -. "First embedding-model download only" .-> HF
```

### Trust boundaries

| Boundary | Data crossing it | Notes |
|---|---|---|
| Terminal → application | Customer ID, name, and query | Demo inputs are currently defined in `main.py`. |
| Application → Ollama | Prompts, retrieved context, and draft responses | Uses `http://localhost:11434` by default; no cloud LLM API key is required. |
| Application → local disk | Vector cache and conversation history | Both directories are excluded from Git. |
| Application → Hugging Face | Embedding-model download | Required on first use unless the model is already cached. |

## Request lifecycle

1. `classify_intent` asks the local model to choose one supported intent. A deterministic keyword classifier acts as a fallback.
2. Memory-recall requests bypass RAG and retrieve earlier interactions for the same customer ID.
3. Other requests retrieve the most relevant knowledge-base chunks from FAISS.
4. The router sends the enriched request to the matching department agent.
5. High-risk wording sends the draft to an interactive human approval prompt.
6. Approved or standard drafts are polished by the supervisor agent.
7. The final interaction is stored in SQLite and printed to the terminal.

## Project layout

```text
langgraph_assignment/
├── .github/workflows/ci.yml      # GitHub Actions checks
├── diagrams/                     # Workflow image and generator
├── docs/                         # Assignment documentation
├── graph/                        # LangGraph assembly and edges
├── knowledge_base/               # RAG source documents
├── memory/                       # SQLite memory implementation
├── nodes/                        # Classifier, agents, approval, and supervisor
├── rag/                          # Loading, chunking, embeddings, and FAISS
├── state/                        # Shared graph state
├── tests/                        # Unit tests
├── .env.example                  # Safe configuration template
├── config.py                     # Runtime configuration
├── main.py                       # Demonstration entry point
├── requirements.txt              # Runtime dependencies
└── requirements-dev.txt          # Test dependencies
```

Runtime files such as `.env`, `memory/*.db`, and `faiss_index/` are intentionally not version-controlled.

## Prerequisites

- Python 3.10 or newer (Python 3.11 is used in CI)
- [Ollama](https://ollama.com/) installed and running
- Internet access on first setup to download Python packages, `qwen2.5`, and the embedding model

No OpenAI or other hosted-model API key is required.

## Quick start

### 1. Clone and enter the repository

```bash
git clone <your-repository-url>
cd langgraph_assignment
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Configure the application

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux or macOS:

```bash
cp .env.example .env
```

Default configuration:

```dotenv
OLLAMA_MODEL=qwen2.5:latest
OLLAMA_BASE_URL=http://localhost:11434
```

### 5. Download and start the local model

```bash
ollama pull qwen2.5
ollama serve
```

If the Ollama desktop application is already running, a separate `ollama serve` process may not be necessary.

### 6. Run the demonstration

```bash
python main.py
```

The included demo runs Sales, Account, Technical, Billing, and Memory Recall requests. The refund example pauses at the human approval node; enter `a` to approve or `r` to reject.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `OLLAMA_MODEL` | `qwen2.5:latest` | Ollama model used by classifiers and agents |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Local or remote Ollama HTTP endpoint |

For a remote Ollama server, protect the endpoint with appropriate network controls. Queries and retrieved business context are sent to whatever host is configured in `OLLAMA_BASE_URL`.

## Knowledge base and RAG

The source material lives in `knowledge_base/`:

- `pricing_guide.txt`
- `technical_manual.txt`
- `faq.txt`
- `company_policy.txt`

On first use, the loader splits these files into overlapping chunks and embeds them with `all-MiniLM-L6-v2`. The resulting FAISS files are written to `faiss_index/` and reused locally.

To rebuild the index, stop the application, delete the local `faiss_index/` directory, and run `python main.py` again. Only load FAISS pickle files created by this project; Python pickle data from an untrusted source can execute malicious code during deserialization.

## Tests

Install development dependencies and run the suite:

```bash
python -m pip install -r requirements-dev.txt
pytest
```

The tests cover deterministic intent routing, high-risk detection, name extraction, graph routing decisions, SQLite storage, customer isolation, and history deletion. They do not require Ollama to be running.

Every push to `main` and every pull request runs compilation and tests through GitHub Actions.

## Generate the workflow diagram

```bash
python diagrams/generate_langgraph_diagram.py
```

The generator reads the compiled LangGraph graph, writes Mermaid source, and attempts to render `diagrams/workflow_diagram.png`. PNG rendering may require access to the Mermaid rendering service; the `.mmd` source is still produced if rendering is unavailable.

## Additional documentation

- [Implementation report](docs/documentation_report.md)
- [Rendered assignment report](Output.pdf)
- [Generated workflow diagram](diagrams/workflow_diagram.png)

## Sample requests

```text
What pricing plans are available?
I forgot my account password.
My application crashes whenever I upload a file.
I need a refund for my annual subscription.
What was my previous support issue?
```

## Security and privacy

- `.env` is ignored; commit only `.env.example` with non-secret defaults.
- SQLite conversation databases are ignored because they may contain customer data.
- FAISS caches are ignored because they are generated artifacts and include pickle data.
- The default LLM endpoint is loopback-only, keeping inference on the workstation.
- The demonstration uses customer IDs and synthetic company data; do not use real personal data without adding retention, access-control, and deletion policies.
- Human approval is a terminal simulation, not an authenticated production authorization system.

## Troubleshooting

### Ollama connection errors

Confirm the server and model are available:

```bash
ollama list
ollama run qwen2.5 "Respond with OK"
```

Then verify that `OLLAMA_BASE_URL` matches the server address.

### First run is slow

The embedding model and Ollama model may still be downloading or warming up. Later runs reuse local model and vector caches.

### High-risk demo appears stuck

It is waiting for a supervisor decision in the terminal. Enter `a` or `r` and press Enter.

### Diagram PNG is not generated

Use the generated `diagrams/workflow_diagram.mmd` in [Mermaid Live](https://mermaid.live/) or rely on the diagrams embedded directly in this README.

## Current scope

This is an educational reference implementation. A production deployment should replace terminal input with an API/UI, use LangGraph interrupts with durable checkpoints, authenticate approvers, encrypt sensitive data, add observability, and enforce data-retention policies.

## License

Released under the [MIT License](LICENSE).

---

Built as an Agentic AI assignment demonstrating orchestration, local inference, RAG, human-in-the-loop control, and persistent conversational memory.
