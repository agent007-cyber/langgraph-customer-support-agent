"""
Task 5: Billing Support Agent
Specialized agent for handling billing-related queries including
invoice requests, payment issues, refund requests, and billing information.
"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from config import get_llm
from state.customer_state import CustomerState
from langchain_core.messages import HumanMessage, SystemMessage


def billing_agent(state: CustomerState) -> dict:
    """
    Billing department agent that handles payment and billing queries.
    
    Uses RAG-retrieved context from knowledge base documents (especially
    company_policy.txt and pricing_guide.txt) to provide accurate billing
    information, refund policies, and payment guidance.
    
    Note: Refund requests are flagged as high-risk and will require
    human supervisor approval before the response is sent to the customer.
    
    Args:
        state: The current CustomerState with retrieved_context populated.
        
    Returns:
        dict: Updated state with 'agent_response' containing the billing response.
    """
    query = state.get("query", "")
    context = state.get("retrieved_context", "")
    customer_name = state.get("customer_name", "Customer")
    is_high_risk = state.get("is_high_risk", False)
    
    print(f"\n{'─' * 50}")
    print(f"  💰 BILLING SUPPORT AGENT")
    print(f"{'─' * 50}")
    print(f"  Processing query for: {customer_name}")
    if is_high_risk:
        print(f"  ⚠️  HIGH-RISK REQUEST DETECTED — Will require human approval")
    
    llm = get_llm(temperature=0.2)
    
    system_prompt = f"""You are a professional Billing Support Agent for ABC Technologies.
Your role is to help customers with invoice requests, payment issues, refund requests,
and billing-related questions.

GUIDELINES:
1. Be empathetic and professional, especially with refund requests.
2. Use the provided context from our company policy and pricing guide.
3. For refund requests: Explain the refund policy clearly (30-day full refund, 20% fee after).
4. For refund requests: Note that the request will be reviewed by a supervisor for approval.
5. For payment issues: Provide clear guidance on troubleshooting payment problems.
6. Include relevant policy details from the knowledge base.
7. Address the customer by name when possible.
8. Keep your response professional and reassuring.

{"NOTE: This is a HIGH-RISK request (refund/cancellation). Draft a thorough response explaining the process and noting that supervisor approval is required." if is_high_risk else ""}

KNOWLEDGE BASE CONTEXT:
{context}

CUSTOMER NAME: {customer_name}"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Customer Query: {query}"),
    ]
    
    try:
        response = llm.invoke(messages)
        agent_response = response.content.strip()
    except Exception as e:
        agent_response = (
            f"Hello {customer_name}, thank you for contacting our Billing department. "
            "I understand your billing concern. "
            "Our refund policy allows full refunds within 30 days of purchase, "
            "with a 20% processing fee applied after that period. "
            "Annual subscription refunds are prorated based on remaining months. "
            "I apologize, but I'm experiencing a temporary issue. "
            "Please contact billing@abctechnologies.com for immediate assistance."
        )
        print(f"  ⚠️  LLM error: {e}. Using fallback response.")
    
    print(f"  ✅ Billing response generated ({len(agent_response)} chars)")
    
    return {
        "agent_response": agent_response,
        "department": "Billing",
    }
