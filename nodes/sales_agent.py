"""Sales agent: answers product, plan and pricing questions."""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from config import get_llm
from state.customer_state import CustomerState
from langchain_core.messages import HumanMessage, SystemMessage


def sales_agent(state: CustomerState) -> dict:
    """Draft a sales reply using the retrieved knowledge-base context."""
    query = state.get("query", "")
    context = state.get("retrieved_context", "")
    customer_name = state.get("customer_name", "Customer")

    print(f"\n{'─' * 50}")
    print(f"  💼 SALES AGENT")
    print(f"{'─' * 50}")
    print(f"  Processing query for: {customer_name}")

    llm = get_llm(temperature=0.3)

    system_prompt = f"""You are a friendly and knowledgeable Sales Support Agent for ABC Technologies.
Your role is to help customers with product information, subscription plans, pricing, and feature details.

GUIDELINES:
1. Be professional, enthusiastic, and helpful.
2. Use the provided context from our knowledge base to give accurate information.
3. If the context contains relevant pricing or plan details, include specific numbers.
4. Highlight the value proposition of our products.
5. If a customer seems interested, mention the 14-day free trial.
6. Address the customer by name when possible.
7. Keep your response concise but comprehensive (3-5 paragraphs max).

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
            f"Thank you for your interest in ABC Technologies, {customer_name}! "
            "We offer three subscription plans: Basic ($29/month), Professional ($79/month), "
            "and Enterprise ($199/month). Each plan comes with a 14-day free trial. "
            "I apologize, but I'm experiencing a temporary issue retrieving detailed information. "
            "Please contact our sales team at sales@abctechnologies.com for personalized assistance."
        )
        print(f"  ⚠️  LLM error: {e}. Using fallback response.")

    print(f"  ✅ Sales response generated ({len(agent_response)} chars)")

    return {
        "agent_response": agent_response,
        "department": "Sales",
    }
