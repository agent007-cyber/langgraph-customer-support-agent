"""State passed between graph nodes."""

from typing import TypedDict, Annotated
from langgraph.graph.message import add_messages


class CustomerState(TypedDict):
    """Everything a query carries as it moves through the workflow."""

    customer_id: str
    customer_name: str

    query: str
    intent: str
    department: str

    is_high_risk: bool

    retrieved_context: str

    agent_response: str
    approval_status: str
    supervisor_response: str

    conversation_history: list[str]

    messages: Annotated[list, add_messages]
