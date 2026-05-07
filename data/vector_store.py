import os
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.documents import Document
from core.config import FAISS_INDEX_PATH, EMBEDDING_MODEL, RETRIEVER_K


class VectorStoreManager:
    """Manages a persistent FAISS vector store — build, load, update, search."""

    def __init__(self):
        self.index_path = FAISS_INDEX_PATH
        self.embeddings = GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL)
        self._store: FAISS | None = None

    # ── Build / Load ──────────────────────────────────────────────────────────

    def build_from_documents(self, documents: list[Document]) -> int:
        """Build a fresh FAISS index from document chunks and persist it."""
        if not documents:
            return 0
        # Build one-by-one to avoid batching issues with Gemini API
        print(f"Embedding chunk 1/{len(documents)}...")
        self._store = FAISS.from_documents([documents[0]], self.embeddings)
        for i, doc in enumerate(documents[1:], 2):
            print(f"Embedding chunk {i}/{len(documents)}...")
            self._store.add_documents([doc])
        self._persist()
        return len(documents)

    def load_existing(self) -> bool:
        """Load a previously saved FAISS index from disk."""
        try:
            if os.path.exists(os.path.join(self.index_path, "index.faiss")):
                self._store = FAISS.load_local(
                    self.index_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True,
                )
                return True
        except Exception:
            pass
        return False

    def add_documents(self, documents: list[Document]):
        """Incrementally add new documents to existing index."""
        if not self._store:
            self.build_from_documents(documents)
            return
        for doc in documents:
            self._store.add_documents([doc])
        self._persist()

    # ── Search ────────────────────────────────────────────────────────────────

    def search(self, query: str, k: int = RETRIEVER_K) -> list[Document]:
        if not self._store:
            return []
        return self._store.similarity_search(query, k=k)

    def as_retriever(self, k: int = RETRIEVER_K):
        if not self._store:
            return None
        return self._store.as_retriever(search_kwargs={"k": k})

    # ── Stats ─────────────────────────────────────────────────────────────────

    def get_stats(self) -> dict:
        persisted = os.path.exists(os.path.join(self.index_path, "index.faiss"))
        count = self._store.index.ntotal if self._store else 0
        return {
            "is_loaded": self._store is not None,
            "persisted_on_disk": persisted,
            "total_vectors": count,
        }

    # ── Internal ──────────────────────────────────────────────────────────────

    def _persist(self):
        os.makedirs(self.index_path, exist_ok=True)
        if self._store:
            self._store.save_local(self.index_path)
