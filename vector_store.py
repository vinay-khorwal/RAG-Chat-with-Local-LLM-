# vector_store.py
import chromadb
import uuid
import ollama
from config import CHROMA_PERSIST_DIR, CHROMA_COLLECTION_NAME, EMBEDDING_MODEL

# Initialize ChromaDB client and collection
try:
    chroma_client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
    collection = chroma_client.get_or_create_collection(name=CHROMA_COLLECTION_NAME)
    print("ChromaDB collection loaded/created successfully.")
except Exception as e:
    print(f"Error initializing ChromaDB: {e}")
    chroma_client = None
    collection = None

def get_query_embedding(text):
    """Generates an embedding for a given text query."""
    response = ollama.embeddings(prompt=text, model=EMBEDDING_MODEL)
    return response['embedding']

def add_chunks(doc_id, filename, chunks):
    """Generates embeddings and adds text chunks to the vector store."""
    if not collection:
        raise ConnectionError("ChromaDB collection is not available.")
        
    for i, chunk_text in enumerate(chunks):
        response = ollama.embeddings(model=EMBEDDING_MODEL, prompt=chunk_text)
        embedding = response["embedding"]
        collection.add(
            ids=[str(uuid.uuid4())],
            embeddings=[embedding],
            documents=[chunk_text],
            # --- THIS IS THE FIX: 'metadays' has been corrected to 'metadatas' ---
            metadatas=[{"doc_id": str(doc_id), "filename": filename, "chunk_num": i}]
        )
    print(f"Successfully added {len(chunks)} chunks for '{filename}' to ChromaDB.")

def query_collection(query_embedding, doc_id=None, n_results=5):
    """Queries the collection for relevant documents."""
    if not collection:
        raise ConnectionError("ChromaDB collection is not available.")

    query_params = {
        'query_embeddings': [query_embedding],
        'n_results': n_results
    }
    if doc_id:
        query_params['where'] = {"doc_id": str(doc_id)}
        print(f"Querying ChromaDB with filter: doc_id = {doc_id} and n_results = {n_results}")
    
    results = collection.query(**query_params)
    return results['documents'][0]

def delete_embeddings_by_doc_id(doc_id):
    """Deletes all embeddings associated with a specific document ID."""
    if not collection:
        raise ConnectionError("ChromaDB collection is not available.")
    
    collection.delete(where={"doc_id": str(doc_id)})
    print(f"Deleted embeddings for doc_id {doc_id} from ChromaDB.")