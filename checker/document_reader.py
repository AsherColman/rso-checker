
from pathlib import Path
from zipfile import ZipFile, BadZipFile

from pypdf import PdfReader
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table


# Document processing limits
MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_TEXT_LENGTH = 100_000
MAX_PDF_PAGES = 100
MAX_DOCX_UNCOMPRESSED_SIZE = 50 * 1024 * 1024
MAX_DOCX_ENTRIES = 1000
MAX_TABLE_DEPTH = 10

ALLOWED_EXTENSIONS = {".txt", ".pdf", ".docx"}


def extract_pdf(path):
    parts = []
    total_length = 0

    with path.open("rb") as file:
        document = PdfReader(file)

        if document.is_encrypted:
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        if len(document.pages) > MAX_PDF_PAGES:
            raise ValueError(
                f"PDF documents cannot exceed "
                f"{MAX_PDF_PAGES} pages."
            )

        for page in document.pages:
            page_text = page.extract_text() or ""

            total_length += len(page_text) + bool(parts)

            if total_length > MAX_TEXT_LENGTH:
                raise ValueError(
                    "The document is too long to process. "
                    "Please upload a shorter constitution."
                )

            parts.append(page_text)

    return "\n".join(parts)


def validate_docx(path):
    try:
        with ZipFile(path, "r") as archive:
            entries = archive.infolist()

            if len(entries) > MAX_DOCX_ENTRIES:
                raise ValueError(
                    "The Word document contains too many "
                    "internal files."
                )

            total_size = sum(
                entry.file_size for entry in entries
            )

            if total_size > MAX_DOCX_UNCOMPRESSED_SIZE:
                raise ValueError(
                    "The Word document is too large "
                    "when decompressed."
                )

            if "word/document.xml" not in archive.namelist():
                raise ValueError(
                    "The uploaded file is not a valid "
                    "Word document."
                )

            if any(entry.flag_bits & 1 for entry in entries):
                raise ValueError(
                    "Encrypted Word documents are not supported."
                )

    except BadZipFile as error:
        raise ValueError(
            "Unable to read the document. "
            "The file may be corrupted or inaccessible."
        ) from error


def iter_docx_text(container, depth=0):
    if depth > MAX_TABLE_DEPTH:
        raise ValueError(
            "The Word document contains excessively "
            "nested tables."
        )

    for block in container.iter_inner_content():

        if isinstance(block, Paragraph):
            yield block.text

        elif isinstance(block, Table):
            seen_cells = set()

            for row in block.rows:
                for cell in row.cells:

                    if cell._tc in seen_cells:
                        continue

                    seen_cells.add(cell._tc)

                    yield from iter_docx_text(
                        cell,
                        depth + 1
                    )


def extract_docx(path):
    validate_docx(path)

    parts = []
    total_length = 0

    with path.open("rb") as file:
        document = Document(file)

        for text in iter_docx_text(document):
            total_length += len(text) + bool(parts)

            if total_length > MAX_TEXT_LENGTH:
                raise ValueError(
                    "The document is too long to process. "
                    "Please upload a shorter constitution."
                )

            parts.append(text)

    return "\n".join(parts)


def extract_text(file_path):
    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            "The selected file does not exist."
        )

    extension = path.suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            "Unsupported file type. "
            "Please use PDF, DOCX, or TXT."
        )

    if path.stat().st_size > MAX_FILE_SIZE:
        raise ValueError(
            "The document exceeds the 10 MB file size limit."
        )

    try:
        if extension == ".txt":
            text = path.read_text(encoding="utf-8")

        elif extension == ".pdf":
            text = extract_pdf(path)

        elif extension == ".docx":
            text = extract_docx(path)

    except UnicodeDecodeError as error:
        raise ValueError(
            "The text file could not be decoded. "
            "Please save it using UTF-8 encoding."
        ) from error

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(
            "Unable to read the document. "
            "The file may be corrupted or inaccessible."
        ) from error

    if len(text) > MAX_TEXT_LENGTH:
        raise ValueError(
            "The document is too long to process. "
            "Please upload a shorter constitution."
        )

    if not text.strip():
        raise ValueError(
            "No readable text was found. "
            "The document may be empty or a scanned image."
        )

    return text
