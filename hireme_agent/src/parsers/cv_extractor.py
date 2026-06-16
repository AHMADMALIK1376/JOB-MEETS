import os
import tempfile

import fitz  # PyMuPDF
from docx import Document


def extract_text(uploaded_file):
    """Extract raw text from a Streamlit-uploaded PDF or DOCX file.

    The file is written to a temporary file on disk, parsed with the right
    library based on its extension, and the temp file is always cleaned up
    (even if extraction fails). Returns the full extracted text as one string.
    """
    name = uploaded_file.name
    ext = os.path.splitext(name)[1].lower()

    if ext not in (".pdf", ".docx"):
        raise ValueError(
            f"Unsupported file type '{ext}'. Please upload a PDF or DOCX file."
        )

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            tmp.write(uploaded_file.getvalue())
            tmp_path = tmp.name

        if ext == ".pdf":
            text = _extract_pdf(tmp_path)
        else:
            text = _extract_docx(tmp_path)
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass

    print(f"[cv_extractor] Extracted {len(text)} characters from {name}")
    return text


def _extract_pdf(path):
    parts = []
    with fitz.open(path) as doc:
        for page in doc:
            parts.append(page.get_text())
    return "\n".join(parts).strip()


def _extract_docx(path):
    doc = Document(path)
    parts = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text:
                    parts.append(cell.text)
    return "\n".join(parts).strip()
