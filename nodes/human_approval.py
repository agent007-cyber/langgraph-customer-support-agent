"""
Task 8: Human-in-the-Loop Approval Node
Implements the human approval process for high-risk customer requests.
High-risk requests include: refund requests, subscription cancellation,
account closure, compensation requests, and escalation to management.

For demonstration purposes, this uses console input to simulate
a human supervisor reviewing and approving/rejecting requests.
"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from state.customer_state import CustomerState


def human_approval(state: CustomerState) -> dict:
    """
    Human-in-the-Loop approval node for high-risk requests.
    
    This node pauses the workflow and presents the request details to
    a human supervisor for review. The supervisor can:
    - Approve: The response proceeds to the supervisor agent for final review.
    - Reject: A rejection response is generated and sent to the customer.
    
    In a production system, this would use LangGraph's interrupt() function
    to pause execution. For this demonstration, we simulate the approval
    process using console input.
    
    Args:
        state: The current CustomerState with agent_response populated.
        
    Returns:
        dict: Updated state with 'approval_status' set to 'approved' or 'rejected'.
    """
    query = state.get("query", "")
    customer_name = state.get("customer_name", "Customer")
    department = state.get("department", "Unknown")
    agent_response = state.get("agent_response", "")
    
    print(f"\n{'=' * 60}")
    print(f"  🛑 HUMAN-IN-THE-LOOP APPROVAL REQUIRED")
    print(f"{'=' * 60}")
    print(f"  ┌─────────────────────────────────────────────┐")
    print(f"  │  ⚠️  HIGH-RISK REQUEST — SUPERVISOR REVIEW  │")
    print(f"  └─────────────────────────────────────────────┘")
    print(f"")
    print(f"  Customer: {customer_name}")
    print(f"  Department: {department}")
    print(f"  Original Query: \"{query}\"")
    print(f"")
    print(f"  ── Proposed Agent Response ──")
    print(f"  {agent_response[:500]}{'...' if len(agent_response) > 500 else ''}")
    print(f"")
    print(f"  {'─' * 50}")
    
    # Simulate human supervisor decision via console input
    while True:
        decision = input("  👤 Supervisor Decision — Approve or Reject? (a/r): ").strip().lower()
        if decision in ["a", "approve", "approved", "yes", "y"]:
            approval_status = "approved"
            print(f"  ✅ Request APPROVED by supervisor")
            break
        elif decision in ["r", "reject", "rejected", "no", "n"]:
            approval_status = "rejected"
            print(f"  ❌ Request REJECTED by supervisor")
            break
        else:
            print(f"  ⚠️  Invalid input. Please enter 'a' to approve or 'r' to reject.")
    
    print(f"{'=' * 60}\n")
    
    # If rejected, update the agent response with a rejection message
    if approval_status == "rejected":
        rejection_response = (
            f"Dear {customer_name},\n\n"
            f"Thank you for contacting ABC Technologies support.\n\n"
            f"After careful review by our team, we are unable to process your "
            f"request at this time. Your request regarding \"{query}\" has been "
            f"reviewed and could not be approved based on our current policies.\n\n"
            f"If you believe this decision should be reconsidered, please contact "
            f"our support team at support@abctechnologies.com or call 1-800-ABC-TECH "
            f"for further assistance.\n\n"
            f"We appreciate your understanding.\n\n"
            f"Best regards,\n"
            f"ABC Technologies Support Team"
        )
        return {
            "approval_status": approval_status,
            "supervisor_response": rejection_response,
        }
    
    return {
        "approval_status": approval_status,
    }
