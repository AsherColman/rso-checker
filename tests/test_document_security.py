
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from docx import Document


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "checker"))

import document_reader
from document_reader import extract_text


# Helper function for generating test PDFs
def create_test_pdf(path, pages):
    document = canvas.Canvas(str(path))

    for text in pages:
        document.drawString(72, 720, text)
        document.showPage()

    document.save()


def test_valid_text_file(tmp_path):
    path = tmp_path / "valid.txt"

    path.write_text(
        "Sample constitution.",
        encoding="utf-8"
    )

    assert extract_text(path) == "Sample constitution."


def test_valid_pdf(tmp_path):
    path = tmp_path / "valid.pdf"

    create_test_pdf(
        path,
        ["Sample constitution."]
    )

    assert "Sample constitution." in extract_text(path)


def test_valid_docx(tmp_path):
    path = tmp_path / "valid.docx"

    document = Document()
    document.add_paragraph("Sample constitution.")
    document.save(str(path))

    assert "Sample constitution." in extract_text(path)


def test_file_size_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(
        document_reader,
        "MAX_FILE_SIZE",
        100
    )

    path = tmp_path / "large.txt"
    path.write_text("x" * 101, encoding="utf-8")

    with pytest.raises(ValueError, match="file size limit"):
        extract_text(path)


def test_pdf_page_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(
        document_reader,
        "MAX_PDF_PAGES",
        2
    )

    path = tmp_path / "too_many_pages.pdf"

    create_test_pdf(
        path,
        ["Page one.", "Page two.", "Page three."]
    )

    with pytest.raises(ValueError, match="cannot exceed"):
        extract_text(path)


def test_password_protected_pdf(tmp_path):
    original_path = tmp_path / "original.pdf"
    protected_path = tmp_path / "protected.pdf"

    create_test_pdf(
        original_path,
        ["Protected document."]
    )

    with original_path.open("rb") as file:
        reader = PdfReader(file)
        writer = PdfWriter()

        for page in reader.pages:
            writer.add_page(page)

        writer.encrypt(
            user_password="userpassword",
            owner_password="ownerpassword",
            algorithm="AES-256"
        )

        with protected_path.open("wb") as output:
            writer.write(output)

    with pytest.raises(
        ValueError,
        match="Password-protected PDFs"
    ):
        extract_text(protected_path)


def test_docx_decompression_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(
        document_reader,
        "MAX_DOCX_UNCOMPRESSED_SIZE",
        100
    )

    path = tmp_path / "large.docx"

    with ZipFile(path, "w") as archive:
        archive.writestr(
            "word/document.xml",
            "x" * 101
        )

    with pytest.raises(
        ValueError,
        match="too large when decompressed"
    ):
        extract_text(path)


def test_docx_entry_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(
        document_reader,
        "MAX_DOCX_ENTRIES",
        2
    )

    path = tmp_path / "too_many_entries.docx"

    with ZipFile(path, "w") as archive:
        archive.writestr("word/document.xml", "sample")
        archive.writestr("file1.xml", "sample")
        archive.writestr("file2.xml", "sample")

    with pytest.raises(
        ValueError,
        match="too many internal files"
    ):
        extract_text(path)


def test_invalid_docx_structure(tmp_path):
    path = tmp_path / "invalid.docx"

    with ZipFile(path, "w") as archive:
        archive.writestr("random.txt", "sample")

    with pytest.raises(
        ValueError,
        match="not a valid Word document"
    ):
        extract_text(path)


def test_pdf_text_length_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(
        document_reader,
        "MAX_TEXT_LENGTH",
        20
    )

    path = tmp_path / "long.pdf"

    create_test_pdf(
        path,
        ["This document exceeds the text limit."]
    )

    with pytest.raises(ValueError, match="too long"):
        extract_text(path)


def test_docx_text_length_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(
        document_reader,
        "MAX_TEXT_LENGTH",
        20
    )

    path = tmp_path / "long.docx"

    document = Document()
    document.add_paragraph(
        "This document exceeds the text limit."
    )
    document.save(str(path))

    with pytest.raises(ValueError, match="too long"):
        extract_text(path)


def test_invalid_text_encoding(tmp_path):
    path = tmp_path / "invalid_encoding.txt"
    path.write_bytes(b"\xff\xfe\xff")

    with pytest.raises(
        ValueError,
        match="could not be decoded"
    ):
        extract_text(path)


def test_whitespace_only_document(tmp_path):
    path = tmp_path / "whitespace.txt"

    path.write_text(
        "   \n\n\t  ",
        encoding="utf-8"
    )

    with pytest.raises(
        ValueError,
        match="No readable text"
    ):
        extract_text(path)


def test_docx_table_text(tmp_path):
    path = tmp_path / "table.docx"

    document = Document()
    table = document.add_table(rows=1, cols=2)

    table.cell(0, 0).text = "Membership"
    table.cell(0, 1).text = "Required membership clause."

    document.save(str(path))

    text = extract_text(path)

    assert "Membership" in text
    assert "Required membership clause." in text


def test_docx_document_order(tmp_path):
    path = tmp_path / "ordered.docx"

    document = Document()
    document.add_paragraph("First paragraph.")

    table = document.add_table(rows=1, cols=1)
    table.cell(0, 0).text = "Middle table."

    document.add_paragraph("Last paragraph.")
    document.save(str(path))

    text = extract_text(path)

    assert (
        text.index("First paragraph.")
        < text.index("Middle table.")
        < text.index("Last paragraph.")
    )


def test_docx_nested_table(tmp_path):
    path = tmp_path / "nested.docx"

    document = Document()

    outer_table = document.add_table(rows=1, cols=1)

    inner_table = outer_table.cell(0, 0).add_table(
        rows=1,
        cols=1
    )

    inner_table.cell(0, 0).text = "Nested clause."

    document.save(str(path))

    assert "Nested clause." in extract_text(path)


def test_docx_merged_cells(tmp_path):
    path = tmp_path / "merged.docx"

    document = Document()
    table = document.add_table(rows=1, cols=2)

    merged_cell = table.cell(0, 0).merge(
        table.cell(0, 1)
    )

    merged_cell.text = "Merged clause."

    document.save(str(path))

    assert extract_text(path).count("Merged clause.") == 1


def test_docx_table_text_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(
        document_reader,
        "MAX_TEXT_LENGTH",
        20
    )

    path = tmp_path / "long_table.docx"

    document = Document()
    table = document.add_table(rows=1, cols=1)

    table.cell(0, 0).text = "x" * 100

    document.save(str(path))

    with pytest.raises(ValueError, match="too long"):
        extract_text(path)


def test_docx_table_depth_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(
        document_reader,
        "MAX_TABLE_DEPTH",
        1
    )

    path = tmp_path / "deep_table.docx"

    document = Document()
    outer_table = document.add_table(rows=1, cols=1)

    inner_table = outer_table.cell(0, 0).add_table(
        rows=1,
        cols=1
    )

    inner_table.cell(0, 0).text = "Nested clause."

    document.save(str(path))

    with pytest.raises(
        ValueError,
        match="excessively nested tables"
    ):
        extract_text(path)