# Documentation Report

## AI-Powered Customer Support Automation System

### Introduction

This project is an AI-powered customer support system built using LangGraph. It automates customer query handling by identifying the user's intent, routing the query to the correct department, retrieving relevant information from a knowledge base, and storing conversation history. The system also supports human approval for sensitive requests such as refunds and account cancellations.

### Objectives

* Classify customer queries automatically.
* Route queries to the correct department.
* Use RAG to provide relevant responses.
* Store conversation history using SQLite.
* Support human approval for high-risk requests.

---

# System Architecture

The workflow is built using LangGraph's StateGraph.

The workflow follows these steps:

1. Customer query enters the system.
2. The intent is classified.
3. The query is routed either to the RAG pipeline or the memory recall node.
4. The appropriate department agent generates a response.
5. If the request is high risk, it is sent for human approval.
6. The supervisor reviews the response.
7. The conversation is stored in SQLite memory.
8. The final response is returned to the customer.

---

# Technologies Used

* LangGraph
* LangChain
* Ollama (Qwen2.5)
* FAISS
* HuggingFace Embeddings
* SQLite
* Graphviz

---

# Implementation

## State

The workflow uses a `CustomerState` TypedDict to store information such as:

* Customer ID
* Customer name
* Customer query
* Intent
* Department
* Retrieved context
* Agent response
* Approval status
* Conversation history

---

## Intent Classification

The intent classifier uses the Qwen2.5 model running locally through Ollama. It classifies customer queries into one of the following categories:

* Sales
* Technical
* Billing
* Account
* Memory Recall

A keyword-based fallback is used if the model does not return a valid result.

---

## Routing

The workflow uses conditional routing to send queries to the correct node.

Depending on the detected intent, the query is routed to:

* Sales Agent
* Technical Agent
* Billing Agent
* Account Agent
* Memory Recall

Billing requests that involve refunds or cancellations are sent for human approval before continuing.

---

## Department Agents

The project contains four department-specific agents.

* Sales Agent
* Technical Agent
* Billing Agent
* Account Agent

Each agent generates responses related to its own department.

---

## RAG Pipeline

The RAG pipeline loads text files from the knowledge base, splits them into smaller chunks, creates embeddings using HuggingFace, and stores them in a FAISS vector database.

When a customer asks a question, the most relevant document chunks are retrieved and provided to the department agent as context.

---

## Memory

SQLite is used to store previous customer interactions.

The memory module can:

* Save conversations
* Retrieve previous conversations
* Format conversation history for later use

---

## Human Approval

Some requests require manual approval before a response is returned.

These include:

* Refund requests
* Subscription cancellations
* Account closure requests
* Compensation requests

For this project, approval is handled through console input.

---

## Supervisor

The supervisor reviews responses before they are returned to the customer. It checks that the response is complete, accurate, and appropriate.

---

# Knowledge Base

The knowledge base contains four text documents:

* `company_policy.txt`
* `pricing_guide.txt`
* `technical_manual.txt`
* `faq.txt`

These documents are used by the RAG pipeline to answer customer queries.

---

# Sample Queries

The project was tested using the following queries:

1. What are the pricing plans available?
2. I forgot my account password.
3. My application crashes whenever I upload a file.
4. I need a refund for my annual subscription.
5. What was my previous support issue?

These queries demonstrate routing through all major parts of the workflow, including RAG retrieval, memory recall, and human approval.

---

# Challenges

Some challenges faced during development were:

* Handling incorrect intent classification from the LLM.
* Downloading embedding models for the first time.
* Implementing human approval without a web interface.
* Managing larger documents for RAG retrieval.

These were handled using keyword fallback logic, FAISS indexing, console-based approval, and document chunking.

---

# Conclusion

This project demonstrates the use of LangGraph to build an AI-powered customer support workflow.

The system includes intent classification, conditional routing, specialized department agents, RAG-based information retrieval, SQLite memory, human approval for sensitive requests, and supervisor review.

Overall, the project successfully meets the assignment requirements and shows how multiple AI components can work together in a single workflow.
