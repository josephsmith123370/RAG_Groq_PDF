"""Segmentador de texto en chunks simples (char-based)"""

def split_text(text: str, chunk_size: int = 1000, overlap: int = 200):
    """Divide `text` en trozos de `chunk_size` con `overlap` caracteres."""
    chunks = []
    start = 0
    length = len(text)
    while start < length:
        end = min(start + chunk_size, length)
        chunks.append(text[start:end])
        start = end - overlap if end < length else end
    return chunks
