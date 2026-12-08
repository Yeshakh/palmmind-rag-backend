
from pathlib import Path
from pypdf import PdfReader


def extract_text(file_path: str) -> str:
    """Extract text from a PDF or TXT file."""

    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".txt":
        text = path.read_text(encoding="utf-8")

    elif extension == ".pdf":
        reader = PdfReader(file_path)

        if reader.is_encrypted:
            raise ValueError("Encrypted PDFs are not supported.")

        pages = []

        for page in reader.pages:
            pages.append(page.extract_text() or "")

        text = "\n".join(pages)

    else:
        raise ValueError("Only PDF and TXT files are supported.")

    if not text.strip():
        raise ValueError("The uploaded document contains no extractable text.")

    return text
