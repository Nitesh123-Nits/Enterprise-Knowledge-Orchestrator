import shutil
import traceback
from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import os

from core.llm import get_llm
from core.memory import ConversationMemory
from core.config import DOCUMENTS_PATH
from data.document_loader import EnterpriseDocumentLoader
from data.vector_store import VectorStoreManager
from data.sql_toolkit import (
    get_db_stats, get_table_data, add_table_row, 
    update_table_row, delete_table_row
)
from agents.sql_agent import SQLSpecialistAgent
from agents.rag_agent import RAGSpecialistAgent
from agents.analytics_agent import AnalyticsAgent
from agents.supervisor import SupervisorAgent
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Enterprise Knowledge Orchestrator API")

# Mount documents folder to serve files
app.mount("/static/docs", StaticFiles(directory=DOCUMENTS_PATH), name="docs")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- System Initialization (Singleton) ---
class SystemState:
    def __init__(self):
        llm = get_llm()
        self.loader = EnterpriseDocumentLoader(DOCUMENTS_PATH)
        self.vs_manager = VectorStoreManager()
        
        # Load existing index or build fresh one
        if not self.vs_manager.load_existing():
            self.refresh_knowledge()
        
        self.sql_agent = SQLSpecialistAgent(llm)
        self.rag_agent = RAGSpecialistAgent(llm, self.vs_manager)
        self.ana_agent = AnalyticsAgent(llm, self.sql_agent, self.rag_agent)
        
        self.memory = ConversationMemory()
        self.supervisor = SupervisorAgent(llm, self.sql_agent, self.rag_agent, self.ana_agent, self.memory)

    def refresh_knowledge(self):
        """Reload documents and rebuild vector store."""
        docs = self.loader.load_all()
        if docs:
            self.vs_manager.build_from_documents(docs)

state = None

@app.on_event("startup")
async def startup_event():
    global state
    state = SystemState()

# --- Models ---
class QueryRequest(BaseModel):
    query: str

class DBRowRequest(BaseModel):
    data: dict

# --- Endpoints ---

@app.post("/chat")
async def chat(request: QueryRequest):
    if not state:
        raise HTTPException(status_code=500, detail="System not initialized")
    try:
        result = state.supervisor.invoke(request.query)
        return result
    except Exception as e:
        print(f"Error in chat endpoint: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def get_stats():
    if not state:
        return {"error": "System not initialized"}
    
    db_stats = get_db_stats()
    vs_stats = state.vs_manager.get_stats()
    doc_stats = state.loader.get_stats()
    
    return {
        "db": db_stats,
        "vector": vs_stats,
        "documents": doc_stats
    }

# --- PDF Management ---

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    if not state:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    file_path = os.path.join(DOCUMENTS_PATH, file.filename)
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Re-index
        state.refresh_knowledge()
        return {"filename": file.filename, "status": "uploaded and indexed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/documents/{filename}")
async def delete_document(filename: str):
    if not state:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    file_path = os.path.join(DOCUMENTS_PATH, filename)
    if os.path.exists(file_path):
        os.remove(file_path)
        state.refresh_knowledge()
        return {"status": "deleted", "filename": filename}
    else:
        raise HTTPException(status_code=404, detail="File not found")

# --- SQL CRUD ---

@app.get("/db/{table_name}")
async def read_table(table_name: str):
    try:
        data = get_table_data(table_name)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/db/{table_name}")
async def create_row(table_name: str, request: DBRowRequest):
    try:
        add_table_row(table_name, request.data)
        return {"status": "created"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/db/{table_name}/{row_id}")
async def update_row_endpoint(table_name: str, row_id: int, request: DBRowRequest):
    try:
        update_table_row(table_name, row_id, request.data)
        return {"status": "updated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/db/{table_name}/{row_id}")
async def delete_row_endpoint(table_name: str, row_id: int):
    try:
        delete_table_row(table_name, row_id)
        return {"status": "deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/clear")
async def clear_chat():
    if state:
        state.memory.clear()
    return {"status": "cleared"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
