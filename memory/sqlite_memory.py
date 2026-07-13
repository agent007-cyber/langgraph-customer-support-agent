"""
Task 7: SQLite-Based Memory for Customer Conversation History
Implements a SQLite database to store and retrieve customer conversation
history. This allows the system to remember previous interactions and
provide contextual responses when customers reference past issues.
"""

import os
import sqlite3
from datetime import datetime

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import SQLITE_DB_PATH


class ConversationMemory:
    """
    SQLite-based memory manager for storing and retrieving customer
    conversation history.
    
    Schema:
        conversations table:
            - id: INTEGER PRIMARY KEY AUTOINCREMENT
            - customer_id: TEXT (unique customer identifier)
            - timestamp: TEXT (ISO format datetime)
            - query: TEXT (customer's original query)
            - response: TEXT (system's response)
            - department: TEXT (department that handled the query)
            - intent: TEXT (classified intent category)
    """
    
    def __init__(self, db_path=None):
        """Initialize the memory manager and create tables if needed."""
        self.db_path = db_path or SQLITE_DB_PATH
        
        # Ensure the directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        # Initialize the database
        self._create_tables()
    
    def _get_connection(self):
        """Create and return a new database connection."""
        return sqlite3.connect(self.db_path)
    
    def _create_tables(self):
        """Create the conversations table if it doesn't exist."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                query TEXT NOT NULL,
                response TEXT NOT NULL,
                department TEXT,
                intent TEXT
            )
        """)
        
        # Create index on customer_id for faster lookups
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_customer_id 
            ON conversations(customer_id)
        """)
        
        conn.commit()
        conn.close()
        print(f"  [Memory] SQLite database initialized at: {self.db_path}")
    
    def store_interaction(self, customer_id, query, response, department="", intent=""):
        """
        Store a customer interaction in the database.
        
        Args:
            customer_id: Unique customer identifier.
            query: The customer's original query.
            response: The system's response to the customer.
            department: The department that handled the query.
            intent: The classified intent of the query.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO conversations (customer_id, timestamp, query, response, department, intent)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            customer_id,
            datetime.now().isoformat(),
            query,
            response,
            department,
            intent,
        ))
        
        conn.commit()
        conn.close()
        print(f"  [Memory] Stored interaction for customer: {customer_id}")
    
    def get_history(self, customer_id, limit=10):
        """
        Retrieve conversation history for a customer.
        
        Args:
            customer_id: Unique customer identifier.
            limit: Maximum number of records to return (default: 10).
            
        Returns:
            list[dict]: List of conversation records, newest first.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, customer_id, timestamp, query, response, department, intent
            FROM conversations
            WHERE customer_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        """, (customer_id, limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        history = []
        for row in rows:
            history.append({
                "id": row[0],
                "customer_id": row[1],
                "timestamp": row[2],
                "query": row[3],
                "response": row[4],
                "department": row[5],
                "intent": row[6],
            })
        
        return history
    
    def get_last_issue(self, customer_id):
        """
        Retrieve the most recent interaction for a customer.
        
        Args:
            customer_id: Unique customer identifier.
            
        Returns:
            dict or None: The most recent conversation record, or None.
        """
        history = self.get_history(customer_id, limit=1)
        return history[0] if history else None
    
    def get_formatted_history(self, customer_id, limit=5):
        """
        Get a formatted string of conversation history for LLM context.
        
        Args:
            customer_id: Unique customer identifier.
            limit: Maximum number of records to include.
            
        Returns:
            str: Formatted conversation history string.
        """
        history = self.get_history(customer_id, limit)
        
        if not history:
            return "No previous conversation history found for this customer."
        
        formatted = []
        for i, record in enumerate(reversed(history), 1):
            formatted.append(
                f"--- Interaction {i} ({record['timestamp']}) ---\n"
                f"Department: {record['department']}\n"
                f"Customer Query: {record['query']}\n"
                f"Response: {record['response']}\n"
            )
        
        return "\n".join(formatted)
    
    def clear_history(self, customer_id):
        """
        Clear all conversation history for a customer.
        
        Args:
            customer_id: Unique customer identifier.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM conversations WHERE customer_id = ?", (customer_id,))
        conn.commit()
        conn.close()
    
    def get_all_records(self):
        """
        Retrieve all records from the database (for demonstration/debugging).
        
        Returns:
            list[dict]: All conversation records.
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, customer_id, timestamp, query, response, department, intent
            FROM conversations
            ORDER BY timestamp ASC
        """)
        
        rows = cursor.fetchall()
        conn.close()
        
        records = []
        for row in rows:
            records.append({
                "id": row[0],
                "customer_id": row[1],
                "timestamp": row[2],
                "query": row[3],
                "response": row[4],
                "department": row[5],
                "intent": row[6],
            })
        
        return records


# Global memory instance
_memory_instance = None


def get_memory():
    """Get the singleton ConversationMemory instance."""
    global _memory_instance
    if _memory_instance is None:
        _memory_instance = ConversationMemory()
    return _memory_instance
