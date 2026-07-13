"""
ABC Technologies — AI-Powered Customer Support Automation System
=================================================================
Main entry point for demonstrating the system with 5 sample queries.

This script:
1. Initializes the RAG vector store (loads and embeds knowledge base documents).
2. Initializes the SQLite memory database.
3. Builds the LangGraph workflow.
4. Runs 5 demonstration queries through the system.
5. Displays formatted results for each query.

Usage:
    python main.py
"""

import os
import sys
import io


if sys.platform.startswith("win"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


from graph.workflow import build_workflow
from memory.sqlite_memory import get_memory
from rag.vector_store import get_vector_store


def print_banner():
    """Print the application banner."""
    print("\n" + "=" * 70)
    print("  ╔═══════════════════════════════════════════════════════════════╗")
    print("  ║   ABC Technologies — AI-Powered Customer Support System      ║")
    print("  ║   Built with LangGraph | RAG | SQLite Memory | HITL          ║")
    print("  ╚═══════════════════════════════════════════════════════════════╝")
    print("=" * 70)


def print_query_header(number, query, expected_path):
    """Print a formatted header for each demo query."""
    print("\n" + "█" * 70)
    print(f"  QUERY {number}")
    print(f"  \"{query}\"")
    print(f"  Expected Path: {expected_path}")
    print("█" * 70)


def print_result(state):
    """Print the formatted result of a query execution."""
    print(f"\n{'━' * 60}")
    print(f"  📋 QUERY RESULT SUMMARY")
    print(f"{'━' * 60}")
    print(f"  Customer:     {state.get('customer_name', 'N/A')}")
    print(f"  Intent:       {state.get('intent', 'N/A')}")
    print(f"  Department:   {state.get('department', 'N/A')}")
    print(f"  High-Risk:    {'⚠️  Yes' if state.get('is_high_risk') else '✅ No'}")
    print(f"  Approval:     {state.get('approval_status', 'N/A')}")
    print(f"")
    print(f"  ── FINAL RESPONSE TO CUSTOMER ──")
    print(f"")
    
    final_response = state.get("supervisor_response", "") or state.get("agent_response", "No response generated.")
    
    for line in final_response.split("\n"):
        print(f"  {line}")
    
    print(f"\n{'━' * 60}")


def run_demo():
    """
    Run the complete demonstration with 5 sample queries.
    
    Queries:
    1. "What are the pricing plans available for your software?" → Sales
    2. "I forgot my account password." → Account
    3. "My application crashes whenever I upload a file." → Technical Support
    4. "I need a refund for my annual subscription." → Billing (requires human approval)
    5. "What was my previous support issue?" → Memory recall
    """
    print_banner()
    
    
    print("\n📚 Step 1: Initializing RAG Vector Store...")
    get_vector_store()
    
    
    print("\n💾 Step 2: Initializing SQLite Memory...")
    memory = get_memory()
    
    
    print("\n🔧 Step 3: Building LangGraph Workflow...")
    app = build_workflow()
    
    
    demo_queries = [
        {
            "number": 1,
            "customer_id": "CUST-001",
            "customer_name": "Customer",
            "query": "What are the pricing plans available for your software?",
            "expected_path": "Sales",
        },
        {
            "number": 2,
            "customer_id": "CUST-002",
            "customer_name": "Customer",
            "query": "I forgot my account password.",
            "expected_path": "Account",
        },
        {
            "number": 3,
            "customer_id": "CUST-003",
            "customer_name": "Customer",
            "query": "My application crashes whenever I upload a file.",
            "expected_path": "Technical Support",
        },
        {
            "number": 4,
            "customer_id": "CUST-004",
            "customer_name": "Customer",
            "query": "I need a refund for my annual subscription.",
            "expected_path": "Billing — requires human approval",
        },
        {
            "number": 5,
            "customer_id": "CUST-001",  
            "customer_name": "Customer",
            "query": "What was my previous support issue?",
            "expected_path": "Memory recall — no department routing",
        },
    ]
    
    
    for demo in demo_queries:
        print_query_header(demo["number"], demo["query"], demo["expected_path"])
        
        
        initial_state = {
            "customer_id": demo["customer_id"],
            "customer_name": demo["customer_name"],
            "query": demo["query"],
            "intent": "",
            "department": "",
            "is_high_risk": False,
            "retrieved_context": "",
            "agent_response": "",
            "approval_status": "not_required",
            "supervisor_response": "",
            "conversation_history": [],
            "messages": [],
        }
        
        try:
            
            result = app.invoke(initial_state)
            print_result(result)
        except Exception as e:
            print(f"\n  ❌ Error processing query: {e}")
            import traceback
            traceback.print_exc()
    
    
    print("\n" + "=" * 70)
    print("  📊 SQLITE MEMORY DATABASE CONTENTS")
    print("=" * 70)
    
    all_records = memory.get_all_records()
    for record in all_records:
        print(f"\n  ID: {record['id']} | Customer: {record['customer_id']} | Dept: {record['department']}")
        print(f"  Time: {record['timestamp']}")
        print(f"  Query: {record['query'][:80]}{'...' if len(record['query']) > 80 else ''}")
        print(f"  Response: {record['response'][:100]}{'...' if len(record['response']) > 100 else ''}")
    
    print(f"\n  Total records in memory: {len(all_records)}")
    print("\n" + "=" * 70)
    print("  ✅ DEMONSTRATION COMPLETE")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    run_demo()
