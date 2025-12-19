"""Carga y extracción de texto desde PDFs"""
from pypdf import PdfReader


def load_pdf(path: str) -> str:
    """Devuelve el texto concatenado de un PDF."""
    text = []
    try:
        reader = PdfReader(path)
        for p in reader.pages:
            text.append(p.extract_text() or "")
    except Exception as e:
        raise RuntimeError(f"Error leyendo PDF: {e}")
    return "\n".join(text)
