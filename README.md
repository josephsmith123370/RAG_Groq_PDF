# 📄 RAG Groq PDF

## Índice

- Descripción General
    - ¿Qué es RAG Groq PDF?
    - Objetivo del Proyecto
    - Casos de Uso
- Arquitectura del Sistema
    - Diagrama de Arquitectura
    - Patrón RAG
- Tecnologías y librerías utilizadas
- Archivo `requirements.txt`
- Instalación rápida
- Estructura del proyecto y responsabilidades de archivos
- Persistencia del índice (guardar / cargar)
- Flujo de ejecución (simplificado)
- Limitaciones conocidas
- Consejos de uso y parámetros clave
- Troubleshooting rápido
- Sugerencias para mejorar
- Referencias y recursos
- Créditos


## 📖 Descripción General

### ¿Qué es RAG Groq PDF?
**RAG Groq PDF** es una aplicación web interactiva que demuestra el poder de la Generación Aumentada por Recuperación (RAG). Permite a los usuarios cargar documentos PDF y conversar con ellos utilizando la velocidad extrema de la API de **Groq** y modelos como **Llama 3**. El sistema procesa el documento, entiende su contenido semántico y genera respuestas precisas basadas en la evidencia encontrada en el texto.

### Objetivo del Proyecto
Proporcionar un prototipo limpio y funcional que demuestre la integración de tecnologías modernas de IA:
-   **RAG (Retrieval-Augmented Generation)**: Conectar LLMs con datos privados.
-   **Inferencia de Baja Latencia**: Uso de LPUs (Language Processing Units) de Groq.
-   **Búsqueda Vectorial**: Indexación semántica eficiente en CPU.

### Casos de Uso
| Caso de Uso | Descripción |
| :--- | :--- |
| **Consulta Documental** | Preguntar detalles específicos sobre contratos o manuales. |
| **Resumen Inteligente** | Obtener los puntos clave de papers académicos. |
| **Auditoría Rápida** | Verificar cláusulas o fechas en documentos legales. |
| **Asistente de Estudio** | Generar preguntas y respuestas sobre materiales de clase. |

---

## 🏗️ Arquitectura del Sistema

### Diagrama de Arquitectura
```ascii
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND                                  │
│                    (Streamlit Web App)                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│  │  Upload PDF │  │  Chat UI    │  │  Sidebar    │             │
│  └─────────────┘  └─────────────┘  └─────────────┘             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    PROCESAMIENTO                                 │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│  │    pypdf    │  │   Custom    │  │  Sentence   │             │
│  │  (Lectura)  │  │  Splitter   │  │ Transformers│             │
│  └─────────────┘  └─────────────┘  └─────────────┘             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    ALMACENAMIENTO                                │
│              ┌─────────────────────┐                            │
│              │    FAISS Vector     │                            │
│              │    Store (RAM)      │                            │
│              └─────────────────────┘                            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    GENERACIÓN                                    │
│              ┌─────────────────────┐                            │
│              │    Groq API         │                            │
│              │ (Llama 3.1 8B Inst) │                            │
│              └─────────────────────┘                            │
└─────────────────────────────────────────────────────────────────┘
```

### Patrón RAG
1.  **Usuario pregunta** ➡️
2.  **Búsqueda semántica** (FAISS) ➡️
 # 📄 RAG Groq PDF

## 📖 Descripción

`RAG Groq PDF` es un prototipo que demuestra cómo combinar recuperación semántica (vector search) con grandes modelos de lenguaje (LLMs) para consultar y conversar con el contenido de documentos PDF. El flujo principal consiste en extraer texto del PDF, dividirlo en fragmentos, convertir esos fragmentos en vectores (embeddings), buscar los fragmentos más relevantes ante una pregunta del usuario y finalmente usar un LLM (a través de la API de Groq) para generar la respuesta enriquecida con el contexto recuperado.

Este proyecto es útil para: consultas documentales, generación de resúmenes, asistentes de estudio y revisiones rápidas de contratos o papers.

---

## ⚙️ Tecnologías y librerías utilizadas

- **Python**: Lenguaje principal del proyecto.
- **Streamlit**: Interfaz web ligera e interactiva para subir PDFs, indexarlos y chatear con el contenido.
- **pypdf**: Lectura y extracción de texto desde archivos PDF (páginas, metadatos, etc.).
- **sentence-transformers**: Modelos para generar embeddings semánticos (por ejemplo `all-MiniLM-L6-v2`).
- **faiss-cpu**: Motor de búsqueda vectorial que permite indexar y buscar vectores de manera eficiente en memoria.
- **numpy / scikit-learn**: Utilidades numéricas y métricas auxiliares para procesamiento.
- **python-dotenv**: Carga de variables de entorno desde `.env` (por ejemplo la API key de Groq).
- **requests**: Peticiones HTTP si el cliente oficial de Groq requiere llamadas REST.
- **groq** (cliente oficial, opcional): SDK/cliente para interactuar con la API de inferencia de Groq si está disponible.

Cómo se usan (resumen):
- Extracción: `pypdf` lee las páginas y devuelve texto plano.
- Chunking: `core/splitter.py` divide el texto en chunks con solapamiento para mantener contexto.
- Embeddings: `sentence-transformers` transforma cada chunk en un vector (embedding).
- Indexación y búsqueda: `faiss-cpu` guarda los embeddings y responde búsquedas por similitud (Top-K).
- Generación: se envía la pregunta + los fragments recuperados al modelo remoto (Groq) para que genere la respuesta final.

---

## 📦 Archivo `requirements.txt`

El proyecto usa las siguientes dependencias (ver [requirements.txt](requirements.txt) para la lista completa y versión concreta):

- streamlit
- python-dotenv
- pypdf
- sentence-transformers
- faiss-cpu
- numpy
- scikit-learn
- requests
- (opcional) groq  # añadir si se usa el SDK oficial

---

## 🛠️ Instalación rápida

1. Clona el repositorio y entra en la carpeta:

```bash
git clone https://github.com/tu-usuario/rag_groq_pdf.git
cd rag_groq_pdf
```

2. Crea y activa un entorno virtual:

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS / Linux:
source .venv/bin/activate
```

3. Instala dependencias:

```bash
pip install -r requirements.txt
```

4. Configura la API Key de Groq en un archivo `.env` (ejemplo):

```properties
GROQ_API_KEY=tu_api_key_aqui
```

5. Ejecuta la aplicación (desarrollo):

```bash
streamlit run app.py
```

Abre `http://localhost:8501` en tu navegador.

---

## 🧩 Estructura del proyecto y responsabilidades de archivos

- `app.py`: Punto de entrada (interfaz Streamlit). Maneja la subida de PDFs, el flujo de indexado y el chat.
- `core/pdf_loader.py`: Extrae texto de PDFs usando `pypdf`.
- `core/splitter.py`: Lógica para dividir texto en fragments (chunking) con solapamiento.
- `core/embeddings.py`: Wrapper para cargar el modelo de `sentence-transformers` y generar embeddings.
- `core/vector_store.py`: Encapsula FAISS (indexación, búsqueda, persistencia en memoria o disco según implementación).
- `core/retriever.py`: Interfaz para realizar búsquedas semánticas (consulta -> embeddings -> top-k).
- `core/rag_chain.py`: Construye el prompt, combina la consulta con el contexto recuperado y llama a la API de Groq.
- `utils/config.py`: Lectura de configuraciones y variables de entorno.
- `data/`: Carpeta para PDFs de ejemplo y cualquier dato de prueba.

---

## 💾 Persistencia del índice (guardar / cargar)

`core/vector_store.FaissStore` ahora incluye métodos para guardar y cargar el índice y sus metadatos en disco.

Ejemplo mínimo de uso:

```python
from core.vector_store import FaissStore
import numpy as np

# Crear store (dim ejemplo 384 para all-MiniLM)
store = FaissStore(dim=384)

# Añadir vectores y documentos (ejemplo)
vecs = np.random.rand(10, 384).astype('float32')
docs = [f"doc_{i}" for i in range(10)]
ids = list(range(10))
store.add(vecs, ids=ids, docs=docs)

# Guardar en disco
store.save('indexes/mi_indice')

# Cargar más tarde
store_loaded = FaissStore.load('indexes/mi_indice')
```

Archivos generados en `indexes/mi_indice`:
- `index.faiss` : binario del índice FAISS
- `metadata.json`: información básica (dimensiones, número de vectores)
- `ids.pkl`, `docs.pkl`: listas serializadas de ids y documentos asociados

Consejo: crea una carpeta `indexes/` en la raíz del proyecto y añade su path a `.gitignore` si no quieres versionar los índices.

---

## 🔁 Flujo de ejecución (simplificado)

1. El usuario sube un PDF desde la UI (`app.py`).
2. `pdf_loader` extrae texto por página.
3. `splitter` divide el texto en chunks. 
4. `embeddings` genera vectores para cada chunk.
5. `vector_store` indexa esos vectores con FAISS.
6. Cuando el usuario hace una pregunta, se genera un embedding para la consulta y se buscan los Top-K chunks más relevantes.
7. `rag_chain` compone un prompt que incluye la pregunta y los fragmentos recuperados y llama a la API de Groq para generar la respuesta.
8. La respuesta se muestra en la UI, idealmente con referencias a los fragments usados.

---

## ⚠️ Limitaciones conocidas

- El extractor no realiza OCR: si el PDF está escaneado (imágenes) hace falta añadir Tesseract o un servicio OCR.
- FAISS en memoria puede consumir RAM; para índices grandes conviene persistir en disco o usar opciones de almacenamiento más avanzadas.
- La calidad de respuesta depende de la precisión de recuperación (recuperar fragments relevantes) y de los prompts enviados al LLM.

---

## 🛠️ Consejos de uso y parámetros clave

- `chunk_size` / `overlap`: Ajusta tamaño de fragmentos y solapamiento para controlar la granularidad del contexto.
- `top_k`: Número de fragments que se mandan al LLM; más fragments ≠ necesariamente mejor.
- `temperature`: Controla creatividad del modelo (0.0-1.0). Para respuestas fieles a la fuente usar valores bajos (0.0–0.3).

---

## 🐞 Troubleshooting rápido

- Si falta la lib `groq`: instala el SDK oficial cuando esté disponible (`pip install groq`) o usa `requests` con la API REST.
- Si no aparece texto al indexar: verifica que el PDF contiene texto seleccionable y no solo imágenes.
- Para reiniciar el estado de Streamlit:

```bash
streamlit cache clear
```

---

## ✅ Sugerencias para mejorar

- Añadir OCR (Tesseract o servicios cloud) para PDFs escaneados.
- Persistir el índice FAISS en disco para no reindexar en cada sesión.
- Añadir pruebas unitarias para `splitter`, `embeddings` y `retriever`.
- Registrar métricas de latencia y precisión (p. ej. evaluación con preguntas/respuestas etiquetadas).

---

## 📚 Referencias y recursos

- Groq API docs: https://docs.groq.com
- Sentence Transformers: https://www.sbert.net/
- FAISS: https://github.com/facebookresearch/faiss

---

## 👥 Créditos

Proyecto desarrollado como prototipo para demostrar un flujo RAG local + inferencia remota (Groq). Si quieres que amplíe este README con ejemplos concretos de comandos, snippets de configuración `.env.example` o una sección de pruebas, dímelo y lo añado.
