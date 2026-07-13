"""
Task 1: LangGraph Workflow Assembly
Assembles the complete Customer Support Automation workflow as a
LangGraph StateGraph. This is the core of the system — it defines
all nodes, edges, and conditional routing logic.

Workflow Flow:
    START → classify_intent → [conditional routing]
      ├── memory_recall → memory_recall_node → END
      └── (sales|technical|billing|account) → rag_retrieve → [route_by_department]
              ├── sales_agent ─────┐
              ├── technical_agent ─┤
              ├── billing_agent ───┤
              └── account_agent ───┘
                        │
                  [check_approval]
                  ├── is_high_risk → human_approval → [approved?]
                  │                    ├── approved → supervisor → store_memory → END
                  │                    └── rejected → store_memory → END
                  └── not high_risk → supervisor → store_memory → END
"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from langgraph.graph import StateGraph, START, END

from state.customer_state import CustomerState
from nodes.intent_classifier import classify_intent
from nodes.router import route_by_intent, route_by_department, route_approval_check, route_after_approval
from nodes.rag_retriever import rag_retrieve
from nodes.sales_agent import sales_agent
from nodes.technical_agent import technical_agent
from nodes.billing_agent import billing_agent
from nodes.account_agent import account_agent
from nodes.human_approval import human_approval
from nodes.supervisor import supervisor
from memory.sqlite_memory import get_memory


def memory_recall_node(state: CustomerState) -> dict:
    """
    Handle memory recall requests by retrieving conversation history from SQLite.
    
    When a customer asks about their previous interactions (e.g., "What was my
    previous issue?"), this node retrieves their history from the SQLite database
    and generates a response.
    
    Args:
        state: The current CustomerState.
        
    Returns:
        dict: Updated state with supervisor_response containing history summary.
    """
    customer_id = state.get("customer_id", "unknown")
    customer_name = state.get("customer_name", "Customer")
    
    print(f"\n{'─' * 50}")
    print(f"  🧠 MEMORY RECALL")
    print(f"{'─' * 50}")
    print(f"  Retrieving history for customer: {customer_id}")
    
    memory = get_memory()
    history = memory.get_formatted_history(customer_id)
    
    if "No previous conversation history" in history:
        response = (
            f"Hello {customer_name}, I checked our records but couldn't find any "
            f"previous support interactions associated with your account (ID: {customer_id}). "
            f"This might be your first time contacting us, or your previous interactions "
            f"may have been under a different account.\n\n"
            f"How can I help you today?\n\n"
            f"Best regards,\n"
            f"ABC Technologies Support Team"
        )
    else:
        response = (
            f"Hello {customer_name}, here is a summary of your previous support interactions:\n\n"
            f"{history}\n"
            f"Is there anything else I can help you with regarding these or any new issues?\n\n"
            f"Best regards,\n"
            f"ABC Technologies Support Team"
        )
    
    print(f"  ✅ Memory recall complete")
    
    return {
        "supervisor_response": response,
        "department": "Memory Recall",
        "agent_response": response,
        "approval_status": "not_required",
    }


def store_memory_node(state: CustomerState) -> dict:
    """
    Store the current interaction in SQLite memory for future reference.
    
    This is the final node before END — it persists the customer's query
    and the system's response to the SQLite database.
    
    Args:
        state: The current CustomerState with final response.
        
    Returns:
        dict: Unchanged state (memory is stored as a side effect).
    """
    customer_id = state.get("customer_id", "unknown")
    query = state.get("query", "")
    department = state.get("department", "")
    intent = state.get("intent", "")
    supervisor_response = state.get("supervisor_response", "")
    
    
    final_response = supervisor_response or state.get("agent_response", "")
    
    print(f"\n{'─' * 50}")
    print(f"  💾 STORING INTERACTION IN MEMORY")
    print(f"{'─' * 50}")
    
    memory = get_memory()
    memory.store_interaction(
        customer_id=customer_id,
        query=query,
        response=final_response,
        department=department,
        intent=intent,
    )
    
    print(f"  ✅ Interaction stored for customer: {customer_id}")
    
    return {}


def build_workflow():
    """
    Build and compile the complete LangGraph workflow.
    
    Creates a StateGraph with all nodes and edges configured for the
    Customer Support Automation System.
    
    Returns:
        CompiledGraph: The compiled LangGraph workflow ready for execution.
    """
    print("\n" + "=" * 60)
    print("  BUILDING LANGGRAPH WORKFLOW")
    print("=" * 60)
    
    
    workflow = StateGraph(CustomerState)
    
    
    workflow.add_node("classify_intent", classify_intent)
    workflow.add_node("rag_retrieve", rag_retrieve)
    workflow.add_node("sales_agent", sales_agent)
    workflow.add_node("technical_agent", technical_agent)
    workflow.add_node("billing_agent", billing_agent)
    workflow.add_node("account_agent", account_agent)
    workflow.add_node("memory_recall_node", memory_recall_node)
    workflow.add_node("human_approval", human_approval)
    workflow.add_node("supervisor", supervisor)
    workflow.add_node("store_memory", store_memory_node)
    
    print("  ✅ All nodes added")
    
    
    workflow.set_entry_point("classify_intent")
    
    
    workflow.add_conditional_edges(
        "classify_intent",
        route_by_intent,
        {
            "rag_retrieve": "rag_retrieve",
            "memory_recall_node": "memory_recall_node",
        }
    )
    
    
    workflow.add_conditional_edges(
        "rag_retrieve",
        route_by_department,
        {
            "sales_agent": "sales_agent",
            "technical_agent": "technical_agent",
            "billing_agent": "billing_agent",
            "account_agent": "account_agent",
        }
    )
    
    
    workflow.add_conditional_edges(
        "sales_agent",
        route_approval_check,
        {"human_approval": "human_approval", "supervisor": "supervisor"}
    )
    workflow.add_conditional_edges(
        "technical_agent",
        route_approval_check,
        {"human_approval": "human_approval", "supervisor": "supervisor"}
    )
    workflow.add_conditional_edges(
        "billing_agent",
        route_approval_check,
        {"human_approval": "human_approval", "supervisor": "supervisor"}
    )
    workflow.add_conditional_edges(
        "account_agent",
        route_approval_check,
        {"human_approval": "human_approval", "supervisor": "supervisor"}
    )
    
    
    workflow.add_conditional_edges(
        "human_approval",
        route_after_approval,
        {
            "supervisor": "supervisor",
            "store_memory": "store_memory",
        }
    )
    
    
    workflow.add_edge("supervisor", "store_memory")
    
    
    workflow.add_edge("store_memory", END)
    
    
    workflow.add_edge("memory_recall_node", "store_memory")
    
    print("  ✅ All edges configured")
    
    
    compiled = workflow.compile()
    
    print("  ✅ Workflow compiled successfully!")
    print("=" * 60 + "\n")
    
    return compiled
