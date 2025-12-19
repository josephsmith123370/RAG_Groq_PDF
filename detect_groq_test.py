from utils.config import settings
from core.rag_chain import _detect_groq_endpoint
print('Usando clave (masked):', (settings.GROQ_API_KEY[:8] + '...') if settings.GROQ_API_KEY else '(vacía)')
res = _detect_groq_endpoint(settings.GROQ_API_KEY)
print('Detectado:', res)
