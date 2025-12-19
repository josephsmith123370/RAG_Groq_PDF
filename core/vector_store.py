"""Almacenamiento vectorial sencillo con FAISS con persistencia.

Esta versión añade métodos para guardar y cargar el índice y los metadatos
(_ids y _docs) a disco para permitir persistencia entre ejecuciones.
"""
import faiss
import numpy as np
import os
import json
import pickle
from typing import Optional


class FaissStore:
    def __init__(self, dim: int, index: Optional[faiss.Index] = None):
        self.dim = dim
        self.index = index if index is not None else faiss.IndexFlatL2(dim)
        self._ids = []
        self._docs = []

    def add(self, vectors: np.ndarray, ids=None, docs=None):
        if vectors.ndim == 1:
            vectors = vectors.reshape(1, -1)
        n = vectors.shape[0]
        if vectors.shape[1] != self.dim:
            raise ValueError(f"Dimensiones del vector ({vectors.shape[1]}) no coinciden con dim={self.dim}")
        self.index.add(vectors.astype('float32'))
        if ids is not None:
            if len(ids) != n:
                raise ValueError("Length of ids must match number of vectors")
            self._ids.extend(ids)
        else:
            start = len(self._ids)
            self._ids.extend(list(range(start, start + n)))
        if docs is not None:
            if len(docs) != n:
                raise ValueError("Length of docs must match number of vectors")
            self._docs.extend(docs)
        else:
            self._docs.extend([None] * n)

    def search(self, query_vector: np.ndarray, k: int = 5):
        if query_vector.ndim == 1:
            query_vector = query_vector.reshape(1, -1)
        D, I = self.index.search(query_vector.astype('float32'), k)
        return D, I

    def get_documents(self, indices):
        """Devuelve una lista (o listas) de documentos para los índices proporcionados.
        `indices` puede ser un ndarray 2D resultante de `index.search`.
        """
        import numpy as _np
        if isinstance(indices, _np.ndarray):
            if indices.ndim == 2:
                docs = []
                for row in indices:
                    docs.append([self._docs[int(i)] if 0 <= int(i) < len(self._docs) else None for i in row])
                return docs
            else:
                return [self._docs[int(i)] if 0 <= int(i) < len(self._docs) else None for i in indices]
        else:
            return [self._docs[int(i)] if 0 <= int(i) < len(self._docs) else None for i in indices]

    # ------------------ Persistencia ------------------
    def save(self, dir_path: str):
        """Guarda el índice FAISS y los metadatos en `dir_path`.

        Archivos generados:
        - index.faiss (FAISS binary)
        - metadata.json (contiene dim y tamaños)
        - ids.pkl (lista de ids)
        - docs.pkl (lista de documentos)
        """
        os.makedirs(dir_path, exist_ok=True)
        index_path = os.path.join(dir_path, "index.faiss")
        faiss.write_index(self.index, index_path)

        meta = {"dim": self.dim, "n_vectors": int(self.index.ntotal)}
        with open(os.path.join(dir_path, "metadata.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f)

        # Guardar ids y docs con pickle (soporta objetos variados)
        with open(os.path.join(dir_path, "ids.pkl"), "wb") as f:
            pickle.dump(self._ids, f)
        with open(os.path.join(dir_path, "docs.pkl"), "wb") as f:
            pickle.dump(self._docs, f)

    @classmethod
    def load(cls, dir_path: str):
        """Carga un FaissStore desde `dir_path`. Lanza excepción si faltan archivos.
        """
        index_path = os.path.join(dir_path, "index.faiss")
        meta_path = os.path.join(dir_path, "metadata.json")
        ids_path = os.path.join(dir_path, "ids.pkl")
        docs_path = os.path.join(dir_path, "docs.pkl")

        if not os.path.exists(index_path):
            raise FileNotFoundError(f"No se encontró el archivo de índice: {index_path}")
        if not os.path.exists(meta_path):
            raise FileNotFoundError(f"No se encontró metadata: {meta_path}")

        index = faiss.read_index(index_path)
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
        dim = int(meta.get("dim"))

        store = cls(dim=dim, index=index)

        # Cargar ids/docs si existen, sino crear listas vacías
        if os.path.exists(ids_path):
            with open(ids_path, "rb") as f:
                store._ids = pickle.load(f)
        else:
            store._ids = []
        if os.path.exists(docs_path):
            with open(docs_path, "rb") as f:
                store._docs = pickle.load(f)
        else:
            store._docs = []

        return store

    def clear(self):
        """Limpia el índice y los metadatos en memoria."""
        self.index.reset()
        self._ids = []
        self._docs = []

