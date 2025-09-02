import io
from pathlib import Path
from typing import List

import PyPDF2
from docx import Document as DocxDocument
from langchain.text_splitter import RecursiveCharacterTextSplitter

from config import settings
from exceptions import UnsupportedFileTypeError


class DocumentProcessor:
    SUPPORTED_EXTENSIONS = {'.pdf', '.docx', '.txt'}

    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len
        )

    def process_document(self, file_content: bytes, filename: str) -> List[str]:
        """Process a document and return text chunks."""
        text = self._extract_text(file_content, filename)
        return self.text_splitter.split_text(text)

    def _extract_text(self, file_content: bytes, filename: str) -> str:
        """Extract text from various file formats."""
        file_extension = Path(filename).suffix.lower()

        if file_extension not in self.SUPPORTED_EXTENSIONS:
            raise UnsupportedFileTypeError(file_extension)

        extractors = {
            '.pdf': self._extract_from_pdf,
            '.docx': self._extract_from_docx,
            '.txt': self._extract_from_txt
        }

        return extractors[file_extension](file_content)

    def _extract_from_pdf(self, file_content: bytes) -> str:
        """Extract text from PDF file."""
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
        return '\n'.join(page.extract_text() for page in pdf_reader.pages)

    def _extract_from_docx(self, file_content: bytes) -> str:
        """Extract text from DOCX file."""
        doc = DocxDocument(io.BytesIO(file_content))
        return '\n'.join(paragraph.text for paragraph in doc.paragraphs)

    def _extract_from_txt(self, file_content: bytes) -> str:
        """Extract text from TXT file."""
        return file_content.decode('utf-8')
