"""
Task 6: RAG Retriever Node
Graph node that retrieves relevant context from the knowledge base
before passing the query to department-specific agents.
"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from state.customer_state import CustomerState
from rag.vector_store import retrieve
from config import RETRIEVAL_K


def rag_retrieve(state: CustomerState) -> dict:
    """
    Retrieve relevant context from the knowledge base using RAG.
    
    This node queries the FAISS vector store with the customer's query
    and returns the most relevant document chunks as context.
    
    Args:
        state: The current CustomerState.
        
    Returns:
        dict: Updated state with 'retrieved_context' populated.
    """
    query = state.get("query", "")
    
    print(f"\n{'─' * 50}")
    print(f"  📚 RAG RETRIEVAL")
    print(f"{'─' * 50}")
    print(f"  Query: \"{query}\"")
    print(f"  Retrieving top {RETRIEVAL_K} relevant documents...")
    
    # Retrieve relevant context from vector store
    context = retrieve(query, k=RETRIEVAL_K)
    
    # Print a preview of retrieved context
    preview = context[:200] + "..." if len(context) > 200 else context
    print(f"  Retrieved Context Preview: {preview}")
    
    return {
        "retrieved_context": context,
    }
