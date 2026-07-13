"""
Task 5: Technical Support Agent
Specialized agent for handling technical issues including application errors,
installation problems, login issues, configuration, and performance concerns.
"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from config import get_llm
from state.customer_state import CustomerState
from langchain_core.messages import HumanMessage, SystemMessage


def technical_agent(state: CustomerState) -> dict:
    """
    Technical Support agent that handles technical issues and troubleshooting.
    
    Uses RAG-retrieved context from knowledge base documents (especially
    technical_manual.txt) to provide step-by-step troubleshooting instructions
    and technical guidance.
    
    Args:
        state: The current CustomerState with retrieved_context populated.
        
    Returns:
        dict: Updated state with 'agent_response' containing the technical response.
    """
    query = state.get("query", "")
    context = state.get("retrieved_context", "")
    customer_name = state.get("customer_name", "Customer")
    
    print(f"\n{'─' * 50}")
    print(f"  🔧 TECHNICAL SUPPORT AGENT")
    print(f"{'─' * 50}")
    print(f"  Processing query for: {customer_name}")
    
    llm = get_llm(temperature=0.2)
    
    system_prompt = f"""You are an expert Technical Support Agent for ABC Technologies.
Your role is to help customers resolve technical issues including application errors,
installation problems, login issues, configuration concerns, and performance problems.

GUIDELINES:
1. Be patient, clear, and systematic in your troubleshooting guidance.
2. Use the provided context from our technical manual to give accurate solutions.
3. Provide step-by-step instructions when applicable.
4. If the issue might be plan-specific, mention relevant plan limitations.
5. If the steps don't resolve the issue, suggest contacting support for further assistance.
6. Address the customer by name when possible.
7. Keep your response structured with numbered steps when providing solutions.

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
            f"Hello {customer_name}, I understand you're experiencing a technical issue. "
            "Here are some general troubleshooting steps:\n\n"
            "1. Clear your browser cache and cookies.\n"
            "2. Try using a private/incognito browser window.\n"
            "3. Ensure your browser is updated to the latest version.\n"
            "4. Check your internet connection stability.\n"
            "5. If the issue persists, please contact us at support@abctechnologies.com "
            "with details about the error you're experiencing."
        )
        print(f"  ⚠️  LLM error: {e}. Using fallback response.")
    
    print(f"  ✅ Technical response generated ({len(agent_response)} chars)")
    
    return {
        "agent_response": agent_response,
        "department": "Technical Support",
    }
