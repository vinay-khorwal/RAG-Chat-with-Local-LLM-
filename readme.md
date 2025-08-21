# Local RAG Chat with LLM Using Ollama 

This project is a powerful, private, and fully local Retrieval-Augmented Generation (RAG) application. It allows you to chat with your own documents (PDFs and images) using local large language models (LLMs) via Ollama, ensuring your data never leaves your machine.

The application features a modern, user-friendly three-pane interface built with Flask, HTML, CSS, and vanilla JavaScript. The backend is modular, robust, and designed for easy extension.

![Application Screenshot](./image.png)  
*(Recommendation: Add your own screenshot of the application and name it `screenshot.png` in the project root)*

---

## Why This Project is Great

- **100% Local and Private**: Your documents and chat history stay on your computer. No data is sent to external APIs. This is ideal for sensitive or private information.
- **Handles Complex Documents**: Thanks to its hybrid text extraction engine, it can process both text-based PDFs and scanned, image-based documents using Tesseract OCR. It seamlessly handles mixed-content files.
- **Intuitive & Responsive UI**: The three-pane layout allows you to view your document list, read a specific document, and chat with the AI assistant simultaneously. The resizable panes and multi-tab document viewer create a productive workflow.
- **Modular & Maintainable Backend**: The Flask backend is structured into logical modules (`database`, `vector_store`, `document_processor`), making the code clean, easy to understand, and simple to debug or extend.
- **Fast & Efficient**: It uses the highly performant `mxbai-embed-large` model for creating accurate embeddings and can be configured with fast chat models like `phi3:mini` for near-instant responses even on a CPU.

---

## Key Features

- **Multiple File Upload**: Supports PDFs, PNG, JPG, JPEG, TIFF, and BMP files.
- **Hybrid Text Extraction**: Automatically uses PyMuPDF for text-based PDFs and falls back to Tesseract OCR for scanned pages and images.
- **Vector Database Integration**: Uses ChromaDB to store document embeddings for efficient similarity searches.
- **Local LLM Integration**: Powered by Ollama, allowing you to use a wide range of open-source models.
- **Context-Aware Chat**: Chat in "Search All Docs" mode or focus your query on a single "Active Tab".
- **Full Document Management**: Upload, view, and delete documents directly from the UI.
- **Persistent State**: Chat history and open tabs are saved in your browser's session storage.

---

## How It Works (The RAG Architecture)

The application follows a classic Retrieval-Augmented Generation workflow:

1. **Document Ingestion & Processing**:
    - When you upload a document, it's saved to the server.
    - The `document_processor` extracts all text. For PDFs, it tries direct text extraction first. If a page has very little text (indicating a scan), it uses **Tesseract OCR** to read the text from the page image. For image files, it uses OCR directly.
    - The extracted text is split into smaller, overlapping **chunks** to ensure semantic context is preserved.

2. **Embedding & Indexing**:
    - Each text chunk is passed to Ollama's `mxbai-embed-large` model to be converted into a numerical vector (**embedding**).
    - These embeddings, along with their source text and metadata (which document they came from), are stored and indexed in a **ChromaDB** vector database.

3. **Retrieval, Augmentation & Generation**:
    - When you ask a question in the chat, your query is also converted into an embedding.
    - The application performs a **similarity search** in ChromaDB to find the text chunks whose embeddings are most similar to your query's embedding.
    - These top-matching chunks (the "context") are retrieved.
    - A carefully crafted **system prompt** is constructed, which instructs the chat LLM to answer your question *based only on the retrieved context*.
    - This combined package (system prompt, context, and your original question) is sent to the chat model (e.g., `phi3:mini`), which generates a final, context-aware answer.

---

## Tech Stack

- **Backend**: Flask, Ollama, ChromaDB, PyMuPDF, Pytesseract
- **Database**: SQLite for document metadata, ChromaDB for vector storage
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (no frameworks)
- **LLM Serving**: Ollama
- **Models**: `mxbai-embed-large` (Embedding), `phi3:mini` or `gemma2:2b` (Chat)

---

## Project Structure

```text
/rag-chat-project/
├── app.py                # Main Flask app with API routes
├── config.py             # Centralized configuration
├── database.py           # Handles all SQLite interactions
├── vector_store.py       # Manages ChromaDB interactions
├── document_processor.py # Text extraction, chunking, embedding
├── index.html            # The frontend UI
├── requirements.txt      # Python dependencies
│
├── uploads/              # (Auto-created) For uploaded files
├── chroma_db/            # (Auto-created) For the vector store
└── documents.db          # (Auto-created) For the database
```

---

## Prerequisites

Before you begin, ensure you have the following installed on your system:

- Python 3.8+ and pip
- Ollama: Download and install from [ollama.com](https://ollama.com)
- Tesseract OCR: The engine required for processing scanned documents

---

## Installation & Setup Guide

### Step 1: Clone the Repository

```bash
git clone https://your-repository-url.com/rag-chat.git
cd rag-chat
```

### Step 2: Create a Python Virtual Environment (Recommended)

```bash
# For macOS/Linux
python3 -m venv venv
source venv/bin/activate

# For Windows
python -m venv venv
.\venv\Scripts\activate
```

### Step 3: Install Python Dependencies

Create a `requirements.txt` file with the following content:

```txt
flask
flask_cors
ollama
PyMuPDF
chromadb
pytesseract
Pillow
```

Then, install the packages:

```bash
pip install -r requirements.txt
```

### Step 4: Set Up Ollama and Download Models

First, ensure the Ollama application is running. Then, pull the required models from the terminal. We recommend `phi3:mini` for fast CPU performance.

```bash
# Pull the embedding model (required)
ollama pull mxbai-embed-large

# Pull a chat model (choose one, phi3 is recommended for CPU)
ollama pull phi3:mini
# or
ollama pull gemma2:2b
```

### Step 5: Install Tesseract OCR Engine

This is a system-level installation and is crucial for the OCR feature.

- **Windows**: Download and run the installer from the [Tesseract at UB Mannheim repository](https://github.com/UB-Mannheim/tesseract/wiki). The `tesseract-ocr-w64-setup-*.exe` is recommended.
- **macOS**: Use Homebrew:  
  `brew install tesseract`
- **Linux (Debian/Ubuntu)**:  
  `sudo apt update && sudo apt install tesseract-ocr`

### Step 6: Configure the Application

Open the `config.py` file.  
Ensure the `CHAT_MODEL` variable matches the model you pulled (e.g., `'phi3:mini'`).

**For Windows users:** You must provide the path to your Tesseract installation. Uncomment and edit the `TESSERACT_CMD` variable.

```python
# Find this line in config.py and update it with your path
TESSERACT_CMD = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

### Step 7: Run the Application

```bash
1. python setup_database.py
2. python app.py
```

The first time you run the app, it will automatically create the `uploads` folder, `chroma_db` directory, and the `documents.db` database file.

Open your web browser and navigate to [http://127.0.0.1:5000](http://127.0.0.1:5000).

---

## How to Use

- **Upload a Document**: Click the "Upload Document" button and select a PDF or image file.
- **View a Document**: Click on any document in the left-hand list. It will open in a new tab in the middle pane.
- **Chat**:
    - By default, the chat will "Search All Docs".
    - When you have a document open in an active tab, the chat mode automatically switches to "Search Active Tab", focusing your questions on that specific document.
- **Delete a Document**: Hover over a document in the list and click the '×' button to permanently delete the file and its associated embeddings.

---

## Troubleshooting

- **Error: tesseract is not installed or it's not in your PATH**  
  This means the Python backend cannot find the Tesseract OCR program. Ensure you have completed Step 5 and, for Windows users, correctly configured the `TESSERACT_CMD` path in Step 6.

- **Slow Chat Responses (Takes Minutes)**  
  This indicates the chat model is running on your CPU. This is expected for larger models.  
  **Solution**: Switch to a smaller, faster model like `'phi3:mini'` in `config.py`. It provides an excellent balance of speed and quality on CPUs. If you have a powerful NVIDIA GPU, ensure your drivers are up to date so Ollama can use it.

- **Error: "File already exists" on upload**  
  You cannot upload two files with the exact same filename. Please rename the file or delete the existing one from the UI before uploading again.

---

