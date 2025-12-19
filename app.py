import streamlit as st
from utils.config import settings
from core.pdf_loader import load_pdf
from core.splitter import split_text
from core.embeddings import embed_texts
from core.vector_store import FaissStore
from core.retriever import Retriever
from core.rag_chain import generate_answer
import tempfile
import os

st.set_page_config(page_title="RAG Groq PDF", layout="wide", page_icon="⚫")

# --- CUSTOM CSS FOR DARK & ORDERED UI ---
st.markdown("""
<style>
    /* Main Background - Force Black/Dark */
    .stApp {
        background-color: #000000;
        color: #ffffff;
    }
    
    /* Sidebar Background */
    [data-testid="stSidebar"] {
        background-color: #111111;
        border-right: 1px solid #333333;
    }

    /* Headers / Titles */
    h1, h2, h3, h4, .stMarkdown {
        color: #ffffff !important;
    }
    
    h1 {
        font-weight: 700;
        text-align: center;
        border-bottom: 1px solid #333;
        padding-bottom: 20px;
        margin-bottom: 30px;
    }

    /* Buttons - Sleek Dark/Grey */
    .stButton > button {
        background-color: #222222;
        color: #ffffff;
        border: 1px solid #444444;
        border-radius: 6px;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        background-color: #333333;
        border-color: #666666;
    }
    
    /* Primary Action Buttons */
    div[data-testid="stSidebar"] .stButton > button {
        width: 100%;
        background-color: #1a1a1a;
        border: 1px solid #333;
    }

    /* Chat Messages - Darker Bubbles */
    .stChatMessage {
        background-color: #0a0a0a;
        border: 1px solid #222;
        border-radius: 8px;
        margin-bottom: 12px;
    }
    
    [data-testid="chatAvatarIcon-user"] {
        background-color: #333 !important;
    }
    [data-testid="chatAvatarIcon-assistant"] {
        background-color: #000 !important;
        border: 1px solid #333;
    }

    /* Input Box */
    .stChatInputContainer {
        padding-bottom: 20px;
    }
    .stChatInputContainer textarea {
        background-color: #111;
        color: white;
        border: 1px solid #333;
    }
    
    /* Expander / Config */
    .streamlit-expanderHeader {
        background-color: #000;
        color: #fff;
        border: 1px solid #333;
    }
    
    /* Tables/Dataframes */
    [data-testid="stDataFrame"] {
        border: 1px solid #333;
    }
</style>
""", unsafe_allow_html=True)

# State Init
if "store" not in st.session_state:
    st.session_state["store"] = None
if "retriever" not in st.session_state:
    st.session_state["retriever"] = None
if "n_chunks" not in st.session_state:
    st.session_state["n_chunks"] = 0
if "indexing" not in st.session_state:
    st.session_state["indexing"] = False
if "history" not in st.session_state:
    st.session_state["history"] = []

# --- SIDEBAR (History & Config) ---
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/artificial-intelligence.png", width=60)
    st.title("RAG PDF")
    
    # 1. Main Actions
    if st.button("➕ Nuevo Chat", type="primary", use_container_width=True):
        st.session_state["history"] = []
        st.rerun()
    
    st.markdown("---")
    
    # 2. History Section
    st.subheader("🕒 Historial")
    if not st.session_state["history"]:
        st.info("Sin consultas recientes.")
    else:
        with st.container(height=300):
            for i, h in enumerate(reversed(st.session_state["history"])):
                q_text = h["q"]
                if len(q_text) > 35:
                    q_text = q_text[:35] + "..."
                st.caption(f"• {q_text}")

    st.markdown("---")
    
    # 3. Settings & Indexing (Grouped for order)
    with st.expander("🛠️ Gestión de Archivos", expanded=False):
        st.markdown("**Subir Documento**")
        uploaded = st.file_uploader("Subir archivo PDF", type=["pdf"], label_visibility="collapsed") 
        
        if uploaded:
            if st.button(" Indexar PDF ", use_container_width=True):
                st.session_state["indexing"] = True
                with st.spinner("Procesando..."):
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                        tmp.write(uploaded.getbuffer())
                        tmp_path = tmp.name
                    try:
                        text = load_pdf(tmp_path)
                        if not text.strip():
                            st.error("PDF vacío.")
                        else:
                            chunks = split_text(text)
                            embs = embed_texts(chunks)
                            store = FaissStore(embs.shape[1])
                            store.add(embs, docs=chunks)
                            st.session_state["store"] = store
                            st.session_state["retriever"] = Retriever(store)
                            st.session_state["n_chunks"] = len(chunks)
                            st.success(f"Listo: {len(chunks)} fragmentos.")
                    except Exception as e:
                        st.error(f"Error: {e}")
                    finally:
                        if os.path.exists(tmp_path):
                            os.remove(tmp_path)
                st.session_state["indexing"] = False
        
        if st.checkbox("Mostrar Configuración Avanzada"):
            st.json(settings)


# --- MAIN AREA ---
st.title("ChatPDF Consultas")

if not st.session_state.get("retriever"):
    st.info("ℹSube un PDF desde el menú lateral para comenzar.")

# Chat History
for msg in st.session_state["history"]:
    with st.chat_message("user"):
        st.write(msg["q"])
    with st.chat_message("assistant"):
        st.write(msg["a"])

# Chat Input
if query := st.chat_input("Escribe tu consulta..."):
    if not st.session_state.get("retriever"):
        st.error(" Falta indexar un documento.")
    else:
        with st.chat_message("user"):
            st.write(query)
        
        with st.chat_message("assistant"):
            with st.spinner("Generando respuesta..."):
                result = generate_answer(query, st.session_state["retriever"], k=10)
                response = result.get("answer")
                st.write(response)
        
        st.session_state["history"].append({"q": query, "a": response})

# Visualizer Overlay
if st.session_state.get("show_data", False):
    st.divider()
    st.markdown("### � Datos en Memoria")
    store = st.session_state.get("store")
    if store and store._docs:
        # Removed use_container_width to match user environment constraints
        st.dataframe(store._docs)
    else:
        st.warning("Índice vacío.")
