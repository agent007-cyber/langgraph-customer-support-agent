"""
Task 6: Document Loader for RAG Pipeline
Loads company knowledge base documents from text files and
splits them into chunks suitable for vector embedding and retrieval.
"""

import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import KNOWLEDGE_BASE_DIR, CHUNK_SIZE, CHUNK_OVERLAP


def load_documents():
    """
    Load all .txt documents from the knowledge base directory.
    
    Returns:
        list: A list of LangChain Document objects loaded from all text files.
    """
    documents = []
    
    
    for filename in os.listdir(KNOWLEDGE_BASE_DIR):
        if filename.endswith(".txt"):
            filepath = os.path.join(KNOWLEDGE_BASE_DIR, filename)
            print(f"  [RAG] Loading document: {filename}")
            loader = TextLoader(filepath, encoding="utf-8")
            documents.extend(loader.load())
    
    print(f"  [RAG] Total documents loaded: {len(documents)}")
    return documents


def split_documents(documents):
    """
    Split documents into smaller chunks for embedding.
    
    Uses RecursiveCharacterTextSplitter to create overlapping chunks,
    ensuring context is preserved across chunk boundaries.
    
    Args:
        documents: List of LangChain Document objects.
        
    Returns:
        list: A list of chunked Document objects ready for embedding.
    """
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    
    chunks = text_splitter.split_documents(documents)
    print(f"  [RAG] Documents split into {len(chunks)} chunks (chunk_size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})")
    return chunks


def load_and_split():
    """
    Convenience function: loads all documents and splits them into chunks.
    
    Returns:
        list: A list of chunked Document objects.
    """
    documents = load_documents()
    return split_documents(documents)
