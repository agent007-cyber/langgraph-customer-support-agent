"""Classifies a query into a department and flags high-risk requests."""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from config import get_llm, HIGH_RISK_KEYWORDS
from state.customer_state import CustomerState
from langchain_core.messages import HumanMessage, SystemMessage


def classify_intent(state: CustomerState) -> dict:
    """Pick the intent for a query, detect high-risk wording, grab the name."""
    query = state.get("query", "")
    customer_name = state.get("customer_name", "Customer")

    print(f"\n{'─' * 50}")
    print(f"  🔍 INTENT CLASSIFICATION")
    print(f"{'─' * 50}")
    print(f"  Query: \"{query}\"")

    llm = get_llm(temperature=0)

    system_prompt = """You are an intent classifier for ABC Technologies customer support system.
Classify the customer query into EXACTLY ONE of these categories:

- sales: Questions about product information, subscription plans, pricing, features, discounts, trials, upgrades
- technical: Application errors, crashes, bugs, installation issues, login problems, configuration, performance, integrations
- billing: Invoice requests, payment issues, payment methods, refund requests, billing information
- account: Password reset, profile updates, account activation, account deactivation, account closure, account settings
- memory_recall: When the customer asks about their previous interactions, past issues, or conversation history

IMPORTANT RULES:
1. Respond with ONLY the category name in lowercase (sales, technical, billing, account, or memory_recall).
2. Do NOT include any other text, explanation, or punctuation.
3. If the query mentions "previous issue", "last time", "past interaction", "what did I ask before", classify as memory_recall.
4. Refund requests go to billing, NOT account.
5. Password reset goes to account, NOT technical."""

    classification_message = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Classify this customer query: \"{query}\""),
    ]

    try:
        response = llm.invoke(classification_message)
        intent = response.content.strip().lower().replace(".", "").replace("'", "").replace('"', '')

        valid_intents = ["sales", "technical", "billing", "account", "memory_recall"]
        if intent not in valid_intents:
            intent = _keyword_fallback(query)
    except Exception as e:
        print(f"  ⚠️  LLM classification failed: {e}")
        intent = _keyword_fallback(query)

    is_high_risk = _check_high_risk(query)
    extracted_name = _extract_name(query, customer_name)

    department_map = {
        "sales": "Sales",
        "technical": "Technical Support",
        "billing": "Billing",
        "account": "Account",
        "memory_recall": "Memory Recall",
    }
    department = department_map.get(intent, "General")

    print(f"  Intent: {intent}")
    print(f"  Department: {department}")
    print(f"  High-Risk: {'⚠️  YES' if is_high_risk else '✅ No'}")
    print(f"  Customer: {extracted_name}")

    return {
        "intent": intent,
        "department": department,
        "is_high_risk": is_high_risk,
        "customer_name": extracted_name,
    }


def _keyword_fallback(query: str) -> str:
    """Best-effort intent guess when the LLM call fails or returns junk."""
    query_lower = query.lower()

    memory_keywords = ["previous issue", "last time", "past interaction", "what did i ask",
                       "earlier", "before", "history", "previous support", "previous query"]
    if any(kw in query_lower for kw in memory_keywords):
        return "memory_recall"

    billing_keywords = ["invoice", "payment", "refund", "billing", "charge", "charged",
                        "transaction", "receipt"]
    if any(kw in query_lower for kw in billing_keywords):
        return "billing"

    technical_keywords = ["crash", "error", "bug", "install", "login problem", "not working",
                          "slow", "performance", "configuration", "upload", "download", "fails"]
    if any(kw in query_lower for kw in technical_keywords):
        return "technical"

    account_keywords = ["password", "reset", "profile", "account", "deactivate", "activate",
                        "close account", "update my"]
    if any(kw in query_lower for kw in account_keywords):
        return "account"

    sales_keywords = ["price", "pricing", "plan", "subscription cost", "discount", "trial",
                      "upgrade", "feature", "product"]
    if any(kw in query_lower for kw in sales_keywords):
        return "sales"

    return "sales"


def _check_high_risk(query: str) -> bool:
    """True if the query contains any high-risk keyword."""
    query_lower = query.lower()
    return any(keyword in query_lower for keyword in HIGH_RISK_KEYWORDS)


def _extract_name(query: str, default_name: str) -> str:
    """Pull a name out of phrases like 'my name is ...', else keep the default."""
    query_lower = query.lower()

    name_patterns = ["my name is ", "i am ", "i'm ", "this is "]
    for pattern in name_patterns:
        if pattern in query_lower:
            idx = query_lower.index(pattern) + len(pattern)
            remaining = query[idx:].strip()
            words = remaining.split()
            name_words = []
            for w in words[:2]:
                cleaned = w.strip(".,!?;:")
                if cleaned.lower() in ["and", "i", "have", "need", "want", "with", "a"]:
                    break
                name_words.append(cleaned)
            if name_words:
                return " ".join(name_words)

    return default_name
