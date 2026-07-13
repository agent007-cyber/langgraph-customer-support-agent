"""
Task 5: Account Support Agent
Specialized agent for handling account-related queries including
password resets, profile updates, account activation/deactivation,
and account closure requests.
"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from config import get_llm
from state.customer_state import CustomerState
from langchain_core.messages import HumanMessage, SystemMessage


def account_agent(state: CustomerState) -> dict:
    """
    Account department agent that handles account management queries.
    
    Uses RAG-retrieved context from knowledge base documents (especially
    faq.txt and company_policy.txt) to provide guidance on password resets,
    profile updates, account activation/deactivation, and related topics.
    
    Note: Account closure requests are flagged as high-risk and will require
    human supervisor approval.
    
    Args:
        state: The current CustomerState with retrieved_context populated.
        
    Returns:
        dict: Updated state with 'agent_response' containing the account response.
    """
    query = state.get("query", "")
    context = state.get("retrieved_context", "")
    customer_name = state.get("customer_name", "Customer")
    is_high_risk = state.get("is_high_risk", False)
    
    print(f"\n{'─' * 50}")
    print(f"  👤 ACCOUNT SUPPORT AGENT")
    print(f"{'─' * 50}")
    print(f"  Processing query for: {customer_name}")
    if is_high_risk:
        print(f"  ⚠️  HIGH-RISK REQUEST DETECTED — Will require human approval")
    
    llm = get_llm(temperature=0.2)
    
    system_prompt = f"""You are a helpful Account Support Agent for ABC Technologies.
Your role is to help customers with account-related issues including password resets,
profile updates, account activation, deactivation, and closure requests.

GUIDELINES:
1. Be helpful and provide clear, step-by-step instructions.
2. Use the provided context from our knowledge base for accurate guidance.
3. For password resets: Guide the customer through the self-service password reset process.
4. For account closure: Note that closure requests require supervisor approval and advise about data retention (90 days).
5. For profile updates: Direct the customer to Account Settings > Profile.
6. Address the customer by name when possible.
7. Include relevant security recommendations (e.g., 2FA setup).

{"NOTE: This is a HIGH-RISK request (account closure/deactivation). Explain the process and note that supervisor approval is required." if is_high_risk else ""}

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
            f"Hello {customer_name}, I'm here to help with your account. "
            "To reset your password:\n\n"
            "1. Go to the login page at https://app.abctechnologies.com\n"
            "2. Click 'Forgot Password'\n"
            "3. Enter your registered email address\n"
            "4. Check your email for the password reset link (arrives within 5 minutes)\n"
            "5. Click the link and set a new password\n\n"
            "The reset link expires after 24 hours. "
            "If you need further assistance, please contact support@abctechnologies.com."
        )
        print(f"  ⚠️  LLM error: {e}. Using fallback response.")
    
    print(f"  ✅ Account response generated ({len(agent_response)} chars)")
    
    return {
        "agent_response": agent_response,
        "department": "Account",
    }
