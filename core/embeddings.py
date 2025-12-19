"""Wrapper simple para embeddings usando sentence-transformers"""
from sentence_transformers import SentenceTransformer
import numpy as np

_model = None

def get_model(name: str = "all-MiniLM-L6-v2") -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(name)
    return _model


def embed_texts(texts):
    model = get_model()
    embs = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
    return np.array(embs)
