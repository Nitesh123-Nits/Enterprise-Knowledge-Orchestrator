import os
from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from core.config import DOCUMENTS_PATH, CHUNK_SIZE, CHUNK_OVERLAP


class EnterpriseDocumentLoader:
    """Loads and chunks TXT/PDF files from the documents/ directory."""

    SUPPORTED = {".txt": TextLoader, ".pdf": PyPDFLoader}

    def __init__(self, docs_path: str = DOCUMENTS_PATH):
        self.docs_path = docs_path
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
        )

    def load_all(self) -> list[Document]:
        all_docs: list[Document] = []
        if not os.path.exists(self.docs_path):
            return all_docs
        for fname in os.listdir(self.docs_path):
            ext = os.path.splitext(fname)[1].lower()
            if ext in self.SUPPORTED:
                chunks = self.load_file(os.path.join(self.docs_path, fname))
                all_docs.extend(chunks)
        return all_docs

    def load_file(self, path: str) -> list[Document]:
        ext = os.path.splitext(path)[1].lower()
        if ext not in self.SUPPORTED:
            return []
        loader = self.SUPPORTED[ext](path)
        raw_docs = loader.load()
        chunks = self.splitter.split_documents(raw_docs)
        # Add metadata
        for i, chunk in enumerate(chunks):
            chunk.metadata["source"] = os.path.basename(path)
            chunk.metadata["chunk_index"] = i
            chunk.metadata["doc_type"] = "policy"
        return chunks

    def get_stats(self) -> dict:
        files = [
            f for f in os.listdir(self.docs_path)
            if os.path.splitext(f)[1].lower() in self.SUPPORTED
        ] if os.path.exists(self.docs_path) else []
        return {"file_count": len(files), "files": files}
