"""
Task 6: Vector Store for RAG Pipeline
Creates and manages a FAISS vector store from chunked knowledge base documents.
Uses HuggingFace sentence-transformers for embedding (free, no API key required).
"""

import os
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from rag.document_loader import load_and_split


FAISS_INDEX_DIR = os.path.join(os.path.dirname(__file__), "..", "faiss_index")


_vector_store = None


def get_embeddings():
    """
    Initialize and return the HuggingFace embedding model.
    Uses 'all-MiniLM-L6-v2' — a lightweight, fast, and free model.
    """
    return HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


def create_vector_store():
    """
    Create a FAISS vector store from knowledge base documents.
    
    Loads documents, splits them into chunks, embeds them using
    HuggingFace sentence-transformers, and stores in a FAISS index.
    
    Returns:
        FAISS: The initialized FAISS vector store.
    """
    print("\n" + "=" * 60)
    print("  INITIALIZING RAG VECTOR STORE")
    print("=" * 60)
    
    # Load and split documents
    chunks = load_and_split()
    
    # Create embeddings and FAISS index
    embeddings = get_embeddings()
    print("  [RAG] Creating FAISS vector index...")
    vector_store = FAISS.from_documents(chunks, embeddings)
    
    # Optionally save the index for future reuse
    os.makedirs(FAISS_INDEX_DIR, exist_ok=True)
    vector_store.save_local(FAISS_INDEX_DIR)
    print(f"  [RAG] FAISS index saved to {FAISS_INDEX_DIR}")
    print("  [RAG] Vector store ready!\n")
    
    return vector_store


def get_vector_store():
    """
    Get the singleton vector store instance.
    Creates it on first call, reuses it on subsequent calls.
    
    Returns:
        FAISS: The FAISS vector store instance.
    """
    global _vector_store
    
    if _vector_store is None:
        # Try to load existing index first
        if os.path.exists(FAISS_INDEX_DIR) and os.listdir(FAISS_INDEX_DIR):
            try:
                embeddings = get_embeddings()
                _vector_store = FAISS.load_local(
                    FAISS_INDEX_DIR,
                    embeddings,
                    allow_dangerous_deserialization=True,
                )
                print("  [RAG] Loaded existing FAISS index from disk.")
            except Exception:
                _vector_store = create_vector_store()
        else:
            _vector_store = create_vector_store()
    
    return _vector_store


def retrieve(query, k=3):
    """
    Retrieve the top-k most relevant document chunks for a given query.
    
    Args:
        query: The search query string.
        k: Number of documents to retrieve (default: 3).
        
    Returns:
        str: Concatenated text of the top-k relevant document chunks.
    """
    store = get_vector_store()
    results = store.similarity_search(query, k=k)
    
    # Concatenate results with source info
    context_parts = []
    for i, doc in enumerate(results, 1):
        source = os.path.basename(doc.metadata.get("source", "unknown"))
        context_parts.append(f"[Source: {source}]\n{doc.page_content}")
    
    return "\n\n---\n\n".join(context_parts)
