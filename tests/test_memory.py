from memory.sqlite_memory import ConversationMemory


def test_store_and_retrieve_interaction(tmp_path):
    memory = ConversationMemory(str(tmp_path / "memory.db"))

    memory.store_interaction(
        customer_id="CUST-TEST",
        query="Why did my upload fail?",
        response="Please retry with a smaller file.",
        department="Technical Support",
        intent="technical",
    )

    record = memory.get_last_issue("CUST-TEST")
    assert record is not None
    assert record["query"] == "Why did my upload fail?"
    assert record["department"] == "Technical Support"
    assert record["intent"] == "technical"


def test_history_is_isolated_by_customer(tmp_path):
    memory = ConversationMemory(str(tmp_path / "memory.db"))
    memory.store_interaction("A", "Query A", "Response A")
    memory.store_interaction("B", "Query B", "Response B")

    assert len(memory.get_history("A")) == 1
    assert memory.get_history("A")[0]["query"] == "Query A"


def test_clear_history(tmp_path):
    memory = ConversationMemory(str(tmp_path / "memory.db"))
    memory.store_interaction("CUST-TEST", "Question", "Answer")

    memory.clear_history("CUST-TEST")

    assert memory.get_history("CUST-TEST") == []

