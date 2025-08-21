# app.py
import flask
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import ollama
import os
import traceback

# Import our structured modules
import config
import database
import vector_store
import document_processor

# --- Initialization ---
app = Flask(__name__)
CORS(app)
database.init_db()  # Initialize the database and tables on startup

# Create upload folder if it doesn't exist
if not os.path.exists(config.UPLOAD_FOLDER):
    os.makedirs(config.UPLOAD_FOLDER)

# --- Helper Functions ---
def allowed_file(filename):
    """Checks if a file's extension is in the allowed set."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in config.ALLOWED_EXTENSIONS

# --- API Routes ---
@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type"}), 400

    try:
        filename = file.filename
        filepath = os.path.join(config.UPLOAD_FOLDER, filename)
        
        if any(doc['filename'] == filename for doc in database.get_all_documents()):
             return jsonify({"error": f"File '{filename}' already exists."}), 409
        
        file.save(filepath)
        
        doc_id = database.add_document(filename, filepath)
        # Re-ingestion must succeed for the document to be useful
        success = document_processor.process_document(filepath, doc_id, filename)

        if not success:
            # If processing fails, return an error to the user
            return jsonify({"error": f"Failed to process and embed text from '{filename}'. Check console for details."}), 500

        return jsonify({"message": f"Successfully uploaded '{filename}'", "doc_id": doc_id, "filename": filename}), 201
    except Exception as e:
        print(f"Error on upload: {e}")
        traceback.print_exc()
        return jsonify({"error": "An internal server error occurred during upload."}), 500

@app.route('/documents', methods=['GET'])
def get_documents():
    docs = database.get_all_documents()
    return jsonify(docs)

@app.route('/documents/<int:doc_id>', methods=['DELETE'])
def delete_document(doc_id):
    doc = database.get_document_by_id(doc_id)
    if doc is None:
        return jsonify({"error": "Document not found."}), 404
    try:
        if os.path.exists(doc['filepath']):
            os.remove(doc['filepath'])
        vector_store.delete_embeddings_by_doc_id(doc_id)
        database.delete_document_by_id(doc_id)
        
        return jsonify({"message": f"Document '{doc['filename']}' deleted successfully."})
    except Exception as e:
        print(f"Error deleting document {doc_id}: {e}")
        traceback.print_exc()
        return jsonify({"error": "Internal server error during deletion."}), 500

@app.route('/view/<path:filename>')
def view_file(filename):
    # Ensure filename is properly decoded for filesystem access
    from werkzeug.utils import safe_join
    from urllib.parse import unquote
    
    try:
        safe_path = safe_join(config.UPLOAD_FOLDER, unquote(filename))
        if not os.path.isfile(safe_path):
            return jsonify({"error": "File not found."}), 404
        return send_from_directory(config.UPLOAD_FOLDER, unquote(filename))
    except Exception as e:
        print(f"Error viewing file {filename}: {e}")
        return jsonify({"error": "Could not retrieve file."}), 404


@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    messages = data.get('messages', [])
    search_mode = data.get('searchMode', 'all')
    doc_id = data.get('documentId', None)

    if not messages:
        return jsonify({"error": "No messages provided"}), 400

    user_query = messages[-1]['content']
    
    try:
        query_embedding = vector_store.get_query_embedding(user_query)
        
        # --- FIX 2: More Robust Retrieval ---
        # Ask for more chunks to increase the chance of finding relevant context
        retrieved_chunks = vector_store.query_collection(query_embedding, doc_id, n_results=7)

        # --- FIX 1: Enhanced Debugging ---
        # This print block is ESSENTIAL for diagnosing RAG issues.
        print("\n" + "="*50)
        print(f"User Query: {user_query}")
        print(f"Search Mode: {search_mode}, Document ID: {doc_id}")
        print(f"Number of chunks retrieved: {len(retrieved_chunks)}")
        print("--- Retrieved Chunks from ChromaDB: ---")
        if retrieved_chunks:
            for i, chunk in enumerate(retrieved_chunks):
                print(f"Chunk {i+1}:\n{chunk[:250]}...\n--------------------")
        else:
            print("!!! No chunks were retrieved from the vector store. !!!")
        print("="*50 + "\n")
        # --- END OF DEBUGGING BLOCK ---

        if not retrieved_chunks:
             return jsonify({"role": "assistant", "content": "I couldn't find any relevant information in the selected document(s) for your query."}), 200

        context_str = "\n\n---\n\n".join(retrieved_chunks)
        
        # --- FIX 3: A More Forceful System Prompt ---
        # This prompt is more direct and less conversational, forcing the LLM to stick to the facts.
        system_prompt = (
            "You are a highly specialized document analysis bot. Your one and only task is to answer the user's question based STRICTLY on the provided context below. "
            "You MUST NOT use any external knowledge or make assumptions. "
            "If the answer is not present in the context, you MUST state exactly: 'The answer to that question is not in the provided document.' "
            "Do not add any pleasantries or apologies. Be direct and quote the context if possible.\n\n"
            f"--- CONTEXT ---\n{context_str}\n--- END OF CONTEXT ---"
        )
        
        messages_with_system_prompt = [{'role': 'system', 'content': system_prompt}] + messages

        response = ollama.chat(
            model=config.CHAT_MODEL,
            messages=messages_with_system_prompt,
            stream=False
        )
        
        assistant_response = dict(response['message'])
        return jsonify(assistant_response)

    except Exception as e:
        print(f"An error occurred during chat: {e}")
        traceback.print_exc()
        return jsonify({"error": "An internal server error occurred."}), 500
    
@app.route('/')
def serve_index():
    return send_from_directory('.', 'index.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)