"""Cadena RAG: recupera contexto y genera respuesta (placeholder para Groq)"""
from core.retriever import Retriever
from utils.config import settings
import requests
from groq import Groq
import os
from typing import Optional
from typing import List


def _build_prompt(query: str, contexts: Optional[list]):
    if not contexts:
        return f"Pregunta: {query}\n\nResponde usando tu conocimiento general."
    # contexts puede ser una lista (por fila) o lista de listas
    if isinstance(contexts, list) and len(contexts) > 0 and isinstance(contexts[0], list):
        # tomar la primera fila (suponemos una sola consulta)
        ctxs = [c for c in contexts[0] if c]
    else:
        ctxs = [c for c in contexts if c]
    joined = "\n\n---\n\n".join(ctxs)
    prompt = f"Contexto:\n{joined}\n\nPregunta: {query}\n\nResponde de forma concisa y cita el contexto cuando sea relevante."
    return prompt


def generate_answer(query: str, retriever: Retriever, k: int = 5):
    """Recupera contexto y llama al SDK de Groq usando chat.completions.create().
    Si no hay API key, devuelve una respuesta simulada.
    """
    D, I, docs = retriever.retrieve(query, k=k)
    prompt = _build_prompt(query, docs)

    api_key = os.getenv("GROQ_API_KEY") or settings.GROQ_API_KEY
    if not api_key:
        return {
            "query": query,
            "context_ids": I.tolist() if hasattr(I, 'tolist') else I,
            "answer": "[Simulado] No hay GROQ_API_KEY configurada. Prompt construido: " + prompt[:400]
        }

    client = Groq(api_key=api_key)
    try:
        resp = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=500,
        )
        # Extraer texto según SDK
        try:
            text = resp.choices[0].message.content
        except Exception:
            try:
                text = resp.choices[0].message
            except Exception:
                text = str(resp)

        return {
            "query": query,
            "context_ids": I.tolist() if hasattr(I, 'tolist') else I,
            "answer": text,
            "raw_response": resp,
        }
    except Exception as e:
        return {
            "query": query,
            "context_ids": I.tolist() if hasattr(I, 'tolist') else I,
            "answer": f"[Error llamando a Groq] {e}",
            "payload_preview": (prompt[:300] + "...") if isinstance(prompt, str) else None,
        }


def _detect_groq_endpoint(api_key: str, base_urls: Optional[List[str]] = None, models: Optional[List[str]] = None):
    """Intenta detectar un endpoint/modelo válido probando combinaciones comunes.
    Devuelve dict con keys: base, model, endpoint si encuentra uno que responda con <400.
    """
    if not api_key:
        return None
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    small_payload = {"prompt": "hello", "max_tokens": 1}

    candidates_base = list(base_urls) if base_urls else []
    if settings.GROQ_API_URL and settings.GROQ_API_URL not in candidates_base:
        candidates_base.insert(0, settings.GROQ_API_URL)
    # añadir bases comunes
    for b in ["https://api.groq.com", "https://api.groq.ai"]:
        if b not in candidates_base:
            candidates_base.append(b)

    models_try = list(models) if models else []
    if settings.GROQ_MODEL and settings.GROQ_MODEL not in models_try:
        models_try.insert(0, settings.GROQ_MODEL)
    # intentos por defecto
    for m in ["groq-1"]:
        if m not in models_try:
            models_try.append(m)

    path_templates = [
        "{base}/v1/models/{model}/completions",
        "{base}/v1/models/{model}/generate",
        "{base}/v1/models/{model}/outputs",
        "{base}/v1/models/{model}/responses",
        "{base}/v1/completions",
        "{base}/v1/outputs",
    ]

    for base in candidates_base:
        for model in models_try:
            for tpl in path_templates:
                if "{model}" in tpl:
                    url = tpl.format(base=base, model=model)
                    payload = small_payload
                else:
                    url = tpl.format(base=base, model=model)
                    payload = {"model": model, **small_payload}
                try:
                    r = requests.post(url, headers=headers, json=payload, timeout=6)
                    # si responde algo distinto de 404 y distinto de 401, consideramos válido
                    if r.status_code < 400:
                        return {"base": base, "model": model, "endpoint": url}
                except Exception:
                    continue
    return None
