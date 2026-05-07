import os

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR        = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH         = os.path.join(BASE_DIR, "database", "enterprise_data.db")
DOCUMENTS_PATH  = os.path.join(BASE_DIR, "documents")
FAISS_INDEX_PATH= os.path.join(BASE_DIR, "faiss_index")

# ── Models ────────────────────────────────────────────────────────────────────
LLM_MODEL       = "gemini-2.0-flash"
EMBEDDING_MODEL = "models/gemini-embedding-2"

# ── RAG / Splitter ────────────────────────────────────────────────────────────
CHUNK_SIZE      = 500
CHUNK_OVERLAP   = 100
RETRIEVER_K     = 3

# ── Memory ────────────────────────────────────────────────────────────────────
MEMORY_WINDOW   = 10
