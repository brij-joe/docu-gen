import logging
import shutil
from pathlib import Path
from typing import List

from PyPDF2 import PdfReader
from docx import Document
from google import genai
from pptx import Presentation

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocStoreService:
    _instance = None

    def __new__(cls, base_folder: str):
        if cls._instance is None:
            cls._instance = super(DocStoreService, cls).__new__(cls)
        return cls._instance

    def __init__(self, base_folder: str):
        if not hasattr(self, '_initialized'):
            self.base_folder = Path(base_folder)
            self.client = genai.Client()
            self._ensure_base_folder()
            self._initialized = True
            logger.info(f"DocStoreService initialized with base folder: {self.base_folder}")

    def _ensure_base_folder(self) -> None:
        """Create the base folder if it doesn't exist."""
        self.base_folder.mkdir(parents=True, exist_ok=True)
        logger.debug(f"Ensured base folder exists: {self.base_folder}")

    def ingest_from_path(self, file_path: str) -> Path:
        logger.info(f"Ingesting document from path: {file_path}")
        source_path = Path(file_path)
        if not source_path.exists():
            logger.error(f"Document not found: {file_path}")
            raise FileNotFoundError(f"Document not found: {file_path}")

        # Check supported file types
        supported_extensions = {".pdf", ".docx", ".pptx", ".txt"}
        if source_path.suffix.lower() not in supported_extensions:
            logger.error(f"Unsupported file type: {source_path.suffix}. Supported types: {supported_extensions}")
            raise ValueError(f"Unsupported file type: {source_path.suffix}. Supported types: {supported_extensions}")

        # Copy file to base folder
        dest_path = self.base_folder / source_path.name
        shutil.copy2(source_path, dest_path)
        logger.info(f"Document ingested to: {dest_path}")
        return dest_path

    def parse_document(self, file_path: str = None) -> str:
        print(f"file_path: {file_path}")
        # check the destination path
        if not file_path:
            raise ValueError(f"Document not found: {file_path}")

        logger.info(f"Parsing document: {file_path}")
        doc_path = Path(file_path)
        if not doc_path.exists():
            logger.error(f"Document not found: {file_path}")
            raise FileNotFoundError(f"Document not found: {file_path}")

        # check for supported file types and extract text accordingly
        suffix = doc_path.suffix.lower()
        if suffix == ".txt":
            text = doc_path.read_text(encoding="utf-8")
            logger.info(f"Parsed TXT document, length: {len(text)}")
            return text
        elif suffix == ".pdf":
            text = self._extract_text_from_pdf(file_path)
            logger.info(f"Parsed PDF document, length: {len(text)}")
            return text
        elif suffix == ".docx":
            text = self._extract_text_from_docx(file_path)
            logger.info(f"Parsed DOCX document, length: {len(text)}")
            return text
        elif suffix == ".pptx":
            text = self._extract_text_from_pptx(file_path)
            logger.info(f"Parsed PPTX document, length: {len(text)}")
            return text
        else:
            logger.error(f"Unsupported file type for parsing: {suffix}")
            raise ValueError(f"Unsupported file type for parsing: {suffix}")

    @staticmethod
    def _extract_text_from_pdf(file_path: str = None) -> str:
        # check the destination path
        doc_path = Path(file_path)
        if not doc_path.exists():
            raise FileNotFoundError(f"Document not found: {file_path}")

        reader = PdfReader(doc_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        logger.debug(f"Extracted text from PDF: {len(text)} characters")
        return text.strip()

    @staticmethod
    def _extract_text_from_docx(file_path: str = None) -> str:
        doc_path = Path(file_path)
        if not doc_path.exists():
            raise FileNotFoundError(f"Document not found: {file_path}")
        doc = Document(file_path)
        text = ""
        for para in doc.paragraphs:
            text += para.text + "\n"
        logger.debug(f"Extracted text from DOCX: {len(text)} characters")
        return text.strip()

    @staticmethod
    def _extract_text_from_pptx(file_path: str = None) -> str:
        doc_path = Path(file_path)
        if not doc_path.exists():
            raise FileNotFoundError(f"Document not found: {file_path}")
        prs = Presentation(file_path)
        text = ""
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text += shape.text + "\n"
        logger.debug(f"Extracted text from PPTX: {len(text)} characters")
        return text.strip()

    @staticmethod
    def chunk_text(text: str, chunk_size: int = 512, chunk_overlap: int = 24) -> List[str]:
        logger.info(f"Chunking text of length {len(text)} with chunk_size={chunk_size}, chunk_overlap={chunk_overlap}")
        chunks = []
        start = 0
        text_length = len(text)
        while start < text_length:
            end = min(start + chunk_size, text_length)
            chunks.append(text[start:end])
            start = end - chunk_overlap
            if end >= text_length:
                break
        logger.info(f"Created {len(chunks)} chunks")
        return chunks
