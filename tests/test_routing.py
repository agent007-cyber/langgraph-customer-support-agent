import pytest

from nodes.router import (
    route_after_approval,
    route_approval_check,
    route_by_department,
    route_by_intent,
)


@pytest.mark.parametrize(
    ("intent", "expected"),
    [
        ("sales", "sales_agent"),
        ("technical", "technical_agent"),
        ("billing", "billing_agent"),
        ("account", "account_agent"),
    ],
)
def test_department_routing(intent, expected):
    assert route_by_department({"intent": intent}) == expected


def test_memory_recall_bypasses_rag():
    assert route_by_intent({"intent": "memory_recall"}) == "memory_recall_node"


def test_regular_intent_uses_rag():
    assert route_by_intent({"intent": "technical"}) == "rag_retrieve"


def test_high_risk_request_requires_approval():
    assert route_approval_check({"is_high_risk": True}) == "human_approval"


def test_approval_routing():
    assert route_after_approval({"approval_status": "approved"}) == "supervisor"
    assert route_after_approval({"approval_status": "rejected"}) == "store_memory"

