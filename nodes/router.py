"""Routing functions used by the graph's conditional edges."""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from state.customer_state import CustomerState


def route_by_intent(state: CustomerState) -> str:
    """Memory questions skip to recall; everything else goes through RAG."""
    intent = state.get("intent", "sales")

    print(f"\n  🔀 ROUTING: Intent '{intent}'", end="")

    if intent == "memory_recall":
        print(" → Memory Recall Node")
        return "memory_recall_node"
    else:
        print(" → RAG Retrieve → Department Agent")
        return "rag_retrieve"


def route_by_department(state: CustomerState) -> str:
    """Send the query to the agent matching its intent."""
    intent = state.get("intent", "sales")

    department_routing = {
        "sales": "sales_agent",
        "technical": "technical_agent",
        "billing": "billing_agent",
        "account": "account_agent",
    }

    target = department_routing.get(intent, "sales_agent")
    print(f"  🔀 DEPARTMENT ROUTING: '{intent}' → {target}")
    return target


def route_approval_check(state: CustomerState) -> str:
    """High-risk requests need a human; the rest go straight to the supervisor."""
    is_high_risk = state.get("is_high_risk", False)

    if is_high_risk:
        print(f"  🔀 APPROVAL CHECK: High-risk request → Human Approval Required")
        return "human_approval"
    else:
        print(f"  🔀 APPROVAL CHECK: Standard request → Supervisor Review")
        return "supervisor"


def route_after_approval(state: CustomerState) -> str:
    """Approved requests get polished; rejected ones are stored and ended."""
    approval_status = state.get("approval_status", "pending")

    if approval_status == "approved":
        print(f"  🔀 POST-APPROVAL: Approved → Supervisor Review")
        return "supervisor"
    else:
        print(f"  🔀 POST-APPROVAL: Rejected → Store Memory & End")
        return "store_memory"
