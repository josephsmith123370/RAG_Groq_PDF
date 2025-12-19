"""Módulo para recuperar documentos relevantes usando el vector store"""
from core.embeddings import embed_texts


class Retriever:
    def __init__(self, store):
        self.store = store

    def retrieve(self, query: str, k: int = 5):
        q_emb = embed_texts([query])[0]
        D, I = self.store.search(q_emb, k=k)
        # intentar obtener los documentos asociados (si el store lo soporta)
        docs = None
        try:
            docs = self.store.get_documents(I)
        except Exception:
            docs = None
        return D, I, docs
