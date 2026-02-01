"""
Content Reader Module
Extracts text content from supported file formats (PDF, DOCX, TXT)
"""
import logging
from pathlib import Path
from typing import Optional

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

try:
    import docx
except ImportError:
    docx = None


logger = logging.getLogger(__name__)


class ContentReader:
    """Extracts text content from various file formats"""
    
    def __init__(self, max_length: int = 1000):
        """
        Initialize content reader
        
        Args:
            max_length: Maximum characters to extract
        """
        self.max_length = max_length
        
        # Check dependencies
        if PyPDF2 is None:
            logger.warning("PyPDF2 not installed. PDF support disabled.")
        if docx is None:
            logger.warning("python-docx not installed. DOCX support disabled.")
    
    def read_file(self, file_path: Path) -> Optional[str]:
        """
        Read and extract text from a file
        
        Args:
            file_path: Path to the file
            
        Returns:
            Extracted text or None if failed
        """
        try:
            suffix = file_path.suffix.lower()
            
            if suffix == '.txt':
                return self._read_txt(file_path)
            elif suffix == '.pdf':
                return self._read_pdf(file_path)
            elif suffix == '.docx':
                return self._read_docx(file_path)
            else:
                logger.warning(f"Unsupported file type: {suffix}")
                return None
                
        except Exception as e:
            logger.error(f"Error reading {file_path}: {e}")
            return None
    
    def _read_txt(self, file_path: Path) -> Optional[str]:
        """Read plain text file"""
        try:
            # Try multiple encodings
            for encoding in ['utf-8', 'utf-16', 'latin-1', 'cp1252']:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        text = f.read(self.max_length)
                        logger.debug(f"Read TXT with {encoding} encoding")
                        return text
                except UnicodeDecodeError:
                    continue
            
            logger.error(f"Could not decode {file_path} with any encoding")
            return None
            
        except Exception as e:
            logger.error(f"Error reading TXT {file_path}: {e}")
            return None
    
    def _read_pdf(self, file_path: Path) -> Optional[str]:
        """Read PDF file"""
        if PyPDF2 is None:
            logger.error("PyPDF2 not available")
            return None
        
        try:
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                
                # Extract text from first few pages
                text = []
                total_chars = 0
                
                for page_num in range(min(3, len(pdf_reader.pages))):
                    page = pdf_reader.pages[page_num]
                    page_text = page.extract_text()
                    
                    if page_text:
                        text.append(page_text)
                        total_chars += len(page_text)
                        
                        if total_chars >= self.max_length:
                            break
                
                result = ' '.join(text)[:self.max_length]
                logger.debug(f"Read {len(result)} chars from PDF")
                return result if result else None
                
        except Exception as e:
            logger.error(f"Error reading PDF {file_path}: {e}")
            return None
    
    def _read_docx(self, file_path: Path) -> Optional[str]:
        """Read DOCX file"""
        if docx is None:
            logger.error("python-docx not available")
            return None
        
        try:
            doc = docx.Document(file_path)
            
            # Extract text from paragraphs
            text = []
            total_chars = 0
            
            for paragraph in doc.paragraphs:
                para_text = paragraph.text
                if para_text.strip():
                    text.append(para_text)
                    total_chars += len(para_text)
                    
                    if total_chars >= self.max_length:
                        break
            
            result = ' '.join(text)[:self.max_length]
            logger.debug(f"Read {len(result)} chars from DOCX")
            return result if result else None
            
        except Exception as e:
            logger.error(f"Error reading DOCX {file_path}: {e}")
            return None
