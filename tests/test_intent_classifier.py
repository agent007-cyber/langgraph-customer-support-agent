import pytest

from nodes.intent_classifier import _check_high_risk, _extract_name, _keyword_fallback


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("What pricing plans do you offer?", "sales"),
        ("Please send my latest invoice", "billing"),
        ("The application crashes during upload", "technical"),
        ("I forgot my password", "account"),
        ("What was my previous support issue?", "memory_recall"),
    ],
)
def test_keyword_fallback_routes_queries(query, expected):
    assert _keyword_fallback(query) == expected


@pytest.mark.parametrize(
    "query",
    [
        "I need a refund",
        "Please cancel my subscription",
        "I want to close account access",
        "Escalate this to a manager",
    ],
)
def test_high_risk_requests_are_flagged(query):
    assert _check_high_risk(query) is True


def test_standard_question_is_not_high_risk():
    assert _check_high_risk("What features are included in the Pro plan?") is False


def test_extract_name_from_query():
    assert _extract_name("My name is Priya and I need help", "Customer") == "Priya"


def test_extract_name_uses_default_when_absent():
    assert _extract_name("I need help with an invoice", "Alex") == "Alex"

