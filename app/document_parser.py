
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from docx import Document


def extract_text(filename: str, file_bytes: bytes) -> str:
    """
    Extract text from PDF or DOCX documents.
    """

    extension = Path(filename).suffix.lower()

    if not file_bytes:
        raise ValueError("The uploaded file is empty.")

    if extension == ".pdf":
        try:
            reader = PdfReader(BytesIO(file_bytes))

            if reader.is_encrypted:
                raise ValueError("Password-protected PDFs are not supported.")

            pages = []

            for page in reader.pages:
                pages.append(page.extract_text() or "")

            extracted_text = "\n".join(pages)

        except ValueError:
            raise
        except Exception as exc:
            raise ValueError(f"Could not read PDF: {exc}")

    elif extension == ".docx":
        try:
            document = Document(BytesIO(file_bytes))

            paragraphs = [
                paragraph.text
                for paragraph in document.paragraphs
                if paragraph.text.strip()
            ]

            tables = []

            for table in document.tables:
                for row in table.rows:
                    cells = [cell.text for cell in row.cells]
                    tables.append(" | ".join(cells))

            extracted_text = "\n".join(paragraphs + tables)

        except Exception as exc:
            raise ValueError(f"Could not read DOCX: {exc}")

    else:
        raise ValueError("Only PDF and DOCX files are supported.")

    if not extracted_text.strip():
        raise ValueError(
            "No readable text found. The PDF may contain scanned images."
        )

    return extracted_text.strip()
