# document_processor.py
import os
import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import vector_store # Our own module
from config import CHUNK_SIZE, CHUNK_OVERLAP, TESSERACT_CMD

# Configure Tesseract if path is provided in config
if TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

class TextSplitter:
    """Splits text into manageable chunks."""
    def __init__(self, chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split(self, text):
        chunks = []
        start = 0
        while start < len(text):
            end = start + self.chunk_size
            chunks.append(text[start:end])
            start += self.chunk_size - self.chunk_overlap
        return chunks

text_splitter = TextSplitter()

def _extract_text_from_image(filepath):
    """Extracts text from an image file using Tesseract OCR."""
    try:
        return pytesseract.image_to_string(Image.open(filepath))
    except Exception as e:
        print(f"Error during OCR on image {filepath}: {e}")
        return ""

def process_document(filepath, doc_id, filename):
    """
    Extracts, chunks, and embeds text from a document (PDF or Image),
    then stores it in the vector store.
    """
    print(f"Processing '{filename}'...")
    full_text = ""
    file_extension = os.path.splitext(filename)[1].lower()

    try:
        # PDF Processing with Hybrid OCR
        if file_extension == '.pdf':
            doc = fitz.open(filepath)
            for page_num, page in enumerate(doc):
                page_text = page.get_text()
                if len(page_text.strip()) < 50: # Heuristic for scanned pages
                    print(f"Page {page_num+1} seems to be scanned, applying OCR...")
                    pix = page.get_pixmap(dpi=300)
                    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                    ocr_text = pytesseract.image_to_string(img)
                    full_text += ocr_text + "\n"
                else:
                    full_text += page_text + "\n"
            doc.close()

        # Image Processing
        elif file_extension in {'.png', '.jpg', 'jpeg', '.tiff', '.bmp'}:
            full_text = _extract_text_from_image(filepath)
        
        else:
            print(f"Unsupported file type: {file_extension}")
            return False

        if not full_text.strip():
            print(f"No text could be extracted from '{filename}'.")
            return False

        chunks = text_splitter.split(full_text)
        vector_store.add_chunks(doc_id, filename, chunks)
        return True

    except Exception as e:
        print(f"Error processing and embedding '{filename}': {e}")
        return False