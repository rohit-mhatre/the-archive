from fastapi import UploadFile
import fitz  # PyMuPDF for PDF processing
import docx
from PIL import Image
import io
from typing import Dict, List
import re

# Optional OCR dependencies
try:
    import paddleocr
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    print("⚠️  PaddleOCR not available. Image processing will be limited.")

class DocumentProcessor:
    def __init__(self):
        # Initialize OCR if available
        if OCR_AVAILABLE:
            self.ocr = paddleocr.PaddleOCR(use_angle_cls=True, lang='en', show_log=False)
        else:
            self.ocr = None

    async def process_upload(self, file: UploadFile) -> Dict:
        """
        Extract text from uploaded file
        Returns: {
            "text": str,
            "file_type": str,
            "metadata": dict
        }
        """
        content = await file.read()
        file_extension = file.filename.split('.')[-1].lower() if '.' in file.filename else ''

        if file.content_type == "application/pdf" or file_extension == 'pdf':
            return self._extract_pdf(content)
        elif file.content_type == "text/plain" or file_extension == 'txt':
            return self._extract_txt(content)
        elif file.content_type and file.content_type.startswith("image/") or file_extension in ['png', 'jpg', 'jpeg']:
            return self._extract_image(content)
        elif "wordprocessingml" in str(file.content_type) or file_extension == 'docx':
            return self._extract_docx(content)
        else:
            raise ValueError(f"Unsupported file type: {file.content_type}")

    def _extract_pdf(self, content: bytes) -> Dict:
        """Extract text from PDF using PyMuPDF"""
        try:
            doc = fitz.open(stream=content, filetype="pdf")
            text = ""
            for page in doc:
                text += page.get_text() + "\n"

            return {
                "text": text.strip(),
                "file_type": "pdf",
                "metadata": {
                    "pages": len(doc),
                    "size": len(content)
                }
            }
        except Exception as e:
            raise ValueError(f"Failed to process PDF: {str(e)}")

    def _extract_txt(self, content: bytes) -> Dict:
        """Extract text from plain text file"""
        try:
            text = content.decode('utf-8')
            return {
                "text": text,
                "file_type": "txt",
                "metadata": {"size": len(content)}
            }
        except UnicodeDecodeError:
            # Try different encodings
            for encoding in ['latin-1', 'cp1252']:
                try:
                    text = content.decode(encoding)
                    return {
                        "text": text,
                        "file_type": "txt",
                        "metadata": {"size": len(content), "encoding": encoding}
                    }
                except UnicodeDecodeError:
                    continue
            raise ValueError("Unable to decode text file")

    def _extract_image(self, content: bytes) -> Dict:
        """Extract text from image using PaddleOCR (if available)"""
        try:
            image = Image.open(io.BytesIO(content))

            if not OCR_AVAILABLE:
                return {
                    "text": "[OCR not available - image text extraction disabled. Install PaddleOCR for full functionality.]",
                    "file_type": "image",
                    "metadata": {
                        "size": len(content),
                        "width": image.width,
                        "height": image.height,
                        "ocr_available": False
                    }
                }

            result = self.ocr.ocr(image, cls=True)

            # Extract text from OCR results
            text_lines = []
            for line in result[0] if result and result[0] else []:
                if line and len(line) > 1:
                    text_lines.append(line[1][0])

            text = "\n".join(text_lines)

            return {
                "text": text,
                "file_type": "image",
                "metadata": {
                    "size": len(content),
                    "width": image.width,
                    "height": image.height,
                    "ocr_available": True
                }
            }
        except Exception as e:
            raise ValueError(f"Failed to process image: {str(e)}")

    def _extract_docx(self, content: bytes) -> Dict:
        """Extract text from Word document"""
        try:
            doc = docx.Document(io.BytesIO(content))
            text = ""

            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"

            # Also extract from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + "\n"

            return {
                "text": text.strip(),
                "file_type": "docx",
                "metadata": {"size": len(content)}
            }
        except Exception as e:
            raise ValueError(f"Failed to process DOCX: {str(e)}")


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """
    Split text into overlapping chunks for better semantic search

    Args:
        text: Full document text
        chunk_size: Target characters per chunk
        overlap: Overlap between chunks (for context continuity)

    Returns:
        List of text chunks
    """
    if not text:
        return []

    # Clean up the text
    text = re.sub(r'\s+', ' ', text.strip())

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size

        # Find a good breaking point (sentence end or word boundary)
        if end < len(text):
            # Look for sentence endings within the last 100 characters
            sentence_end = max(
                text.rfind('. ', start, end),
                text.rfind('! ', start, end),
                text.rfind('? ', start, end)
            )

            if sentence_end > start + chunk_size * 0.7:  # If we found a sentence end reasonably close
                end = sentence_end + 1
            else:
                # Look for word boundary
                space_pos = text.rfind(' ', start, end)
                if space_pos > start:
                    end = space_pos

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        # Move start position with overlap
        start = max(start + 1, end - overlap)

    return chunks
