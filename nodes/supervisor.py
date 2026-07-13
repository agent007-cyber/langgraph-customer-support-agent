"""
Task 9: Supervisor Agent
Validates and improves agent responses before they are sent to customers.
Acts as a quality control layer ensuring responses are accurate,
professional, and aligned with company policies.
"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from config import get_llm
from state.customer_state import CustomerState
from langchain_core.messages import HumanMessage, SystemMessage


def supervisor(state: CustomerState) -> dict:
    """
    Supervisor agent that validates and polishes department agent responses.
    
    This node reviews the agent's draft response for:
    1. Accuracy — ensures information matches the knowledge base context.
    2. Tone — ensures the response is professional, empathetic, and helpful.
    3. Completeness — ensures all parts of the customer's query are addressed.
    4. Policy compliance — ensures the response follows company policies.
    
    The supervisor produces the final response that will be sent to the customer.
    
    Args:
        state: The current CustomerState with agent_response populated.
        
    Returns:
        dict: Updated state with 'supervisor_response' containing the final response.
    """
    query = state.get("query", "")
    agent_response = state.get("agent_response", "")
    context = state.get("retrieved_context", "")
    customer_name = state.get("customer_name", "Customer")
    department = state.get("department", "Unknown")
    approval_status = state.get("approval_status", "not_required")
    
    print(f"\n{'─' * 50}")
    print(f"  🎯 SUPERVISOR REVIEW")
    print(f"{'─' * 50}")
    print(f"  Reviewing response from: {department}")
    
    llm = get_llm(temperature=0.2)
    
    system_prompt = f"""You are a Senior Supervisor at ABC Technologies Customer Support.
Your role is to review and improve the agent's draft response before it is sent to the customer.

REVIEW CRITERIA:
1. ACCURACY: Verify information matches the knowledge base context provided.
2. TONE: Ensure the response is professional, empathetic, and friendly.
3. COMPLETENESS: Ensure all aspects of the customer's query are addressed.
4. POLICY COMPLIANCE: Ensure the response follows company policies.
5. CLARITY: Ensure the response is clear and easy to understand.
6. FORMATTING: Improve formatting if needed (use bullet points, numbered steps).

INSTRUCTIONS:
- If the agent response is good, polish it slightly and return the improved version.
- If there are issues, fix them and return the corrected response.
- Always address the customer by name ({customer_name}).
- Add a professional sign-off from "ABC Technologies Support Team".
- Do NOT add any internal notes or review comments — only output the final customer-facing response.
{"- Note: This request was approved by a human supervisor." if approval_status == "approved" else ""}

KNOWLEDGE BASE CONTEXT (for fact-checking):
{context}

CUSTOMER NAME: {customer_name}
DEPARTMENT: {department}
ORIGINAL QUERY: {query}"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"AGENT'S DRAFT RESPONSE:\n\n{agent_response}\n\nPlease review and provide the final polished response for the customer."),
    ]
    
    try:
        response = llm.invoke(messages)
        supervisor_response = response.content.strip()
    except Exception as e:
        # If supervisor LLM fails, use the agent response as-is with a sign-off
        supervisor_response = (
            f"{agent_response}\n\n"
            f"Best regards,\n"
            f"ABC Technologies Support Team"
        )
        print(f"  ⚠️  Supervisor LLM error: {e}. Using agent response as final.")
    
    print(f"  ✅ Supervisor review complete ({len(supervisor_response)} chars)")
    
    return {
        "supervisor_response": supervisor_response,
    }
