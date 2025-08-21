# config.py

# --- File System Paths ---
UPLOAD_FOLDER = 'uploads'
DATABASE_FILE = 'documents.db'
CHROMA_PERSIST_DIR = 'chroma_db'

# --- ChromaDB/Vector Store Settings ---
CHROMA_COLLECTION_NAME = "documents"

# --- Model Configuration ---
EMBEDDING_MODEL = 'mxbai-embed-large'
CHAT_MODEL = 'gemma2:2b'

# --- Document Processing ---
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# --- Allowed File Types ---
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'tiff', 'bmp'}

# --- Tesseract OCR Configuration ---
# For Windows users: If Tesseract is not in your PATH, set the path here
TESSERACT_CMD = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
# TESSERACT_CMD = None