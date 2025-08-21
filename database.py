# database.py
import sqlite3
import os
from config import DATABASE_FILE

def get_db_connection():
    """Establishes a connection to the SQLite database."""
    conn = sqlite3.connect(DATABASE_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database and creates the 'documents' table if it doesn't exist."""
    if os.path.exists(DATABASE_FILE):
        return # Avoid re-initializing
        
    print("Initializing new database...")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL UNIQUE,
            filepath TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()
    print("Database initialized successfully.")

def add_document(filename, filepath):
    """Adds a new document record to the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO documents (filename, filepath) VALUES (?, ?)', (filename, filepath))
    doc_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return doc_id

def get_all_documents():
    """Retrieves all documents from the database."""
    conn = get_db_connection()
    docs = conn.execute('SELECT id, filename FROM documents ORDER BY created_at DESC').fetchall()
    conn.close()
    return [dict(doc) for doc in docs]

def get_document_by_id(doc_id):
    """Retrieves a single document by its ID."""
    conn = get_db_connection()
    doc = conn.execute('SELECT * FROM documents WHERE id = ?', (doc_id,)).fetchone()
    conn.close()
    return dict(doc) if doc else None
    
def delete_document_by_id(doc_id):
    """Deletes a document record from the database by its ID."""
    conn = get_db_connection()
    conn.execute('DELETE FROM documents WHERE id = ?', (doc_id,))
    conn.commit()
    conn.close()