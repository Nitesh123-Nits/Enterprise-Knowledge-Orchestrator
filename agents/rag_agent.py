from langchain_core.tools import tool
from data.vector_store import VectorStoreManager
from core.config import RETRIEVER_K

class RAGSpecialistAgent:
    """Agent specialized in semantic search over enterprise documents."""

    def __init__(self, llm, vector_store: VectorStoreManager):
        self.llm = llm
        self.vs = vector_store

    def query(self, question: str) -> dict:
        """Search for policy information and synthesize an answer."""
        # 1. Retrieve
        docs = self.vs.search(question, k=RETRIEVER_K)
        
        if not docs:
            return {
                "answer": "I couldn't find any relevant policy information in the knowledge base.",
                "traces": [],
                "source": "rag"
            }

        context = "\n\n".join([f"Source: {d.metadata.get('source')}\nContent: {d.page_content}" for d in docs])
        
        # 2. Synthesize
        prompt = f"""You are an HR and Policy Specialist. 
Use the following context from enterprise policy documents to answer the user's question.
If the answer is not in the context, say you don't know.
Always cite the source document name in your answer.

CONTEXT:
{context}

USER QUESTION:
{question}
"""
        response = self.llm.invoke(prompt)
        
        # 3. Create trace
        traces = [{
            "agent": "RAG Specialist",
            "tool": "Semantic Search",
            "input": question,
            "output": f"Found {len(docs)} relevant chunks from: " + ", ".join(list(set([d.metadata.get('source') for d in docs]))),
            "icon": "📚"
        }]
        
        return {
            "answer": response.content,
            "traces": traces,
            "source": "rag"
        }
