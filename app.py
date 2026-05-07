import streamlit as st
import os
from core.llm import get_llm
from core.memory import ConversationMemory
from core.config import DOCUMENTS_PATH
from data.document_loader import EnterpriseDocumentLoader
from data.vector_store import VectorStoreManager
from data.sql_toolkit import get_db_stats
from agents.sql_agent import SQLSpecialistAgent
from agents.rag_agent import RAGSpecialistAgent
from agents.analytics_agent import AnalyticsAgent
from agents.supervisor import SupervisorAgent

# --- Page Config ---
st.set_page_config(
    page_title="Enterprise Knowledge Orchestrator v2.0",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom Styling ---
st.markdown("""
<style>
    .main { background-color: #0e1117; }
    .stChatMessage { border-radius: 10px; margin-bottom: 10px; }
    .trace-card { 
        background-color: #1a1c24; 
        border: 1px solid #30363d; 
        border-radius: 8px; 
        padding: 15px; 
        margin-bottom: 10px;
    }
    .agent-badge {
        background: linear-gradient(135deg, #6366f1, #a78bfa);
        color: white;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 0.75rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# --- Session State / Initialization ---
@st.cache_resource
def initialize_system():
    # 1. Models
    llm = get_llm()
    
    # 2. Data Layer
    loader = EnterpriseDocumentLoader(DOCUMENTS_PATH)
    vs_manager = VectorStoreManager()
    
    if not vs_manager.load_existing():
        with st.status("Building knowledge base from documents...", expanded=True) as status:
            st.write("Loading TXT/PDF files...")
            docs = loader.load_all()
            st.write(f"Indexing {len(docs)} chunks...")
            vs_manager.build_from_documents(docs)
            status.update(label="Knowledge base ready!", state="complete")
    
    # 3. Agents
    sql_agent = SQLSpecialistAgent(llm)
    rag_agent = RAGSpecialistAgent(llm, vs_manager)
    ana_agent = AnalyticsAgent(llm, sql_agent, rag_agent)
    
    # 4. Supervisor
    memory = ConversationMemory()
    supervisor = SupervisorAgent(llm, sql_agent, rag_agent, ana_agent, memory)
    
    return supervisor, vs_manager, loader

supervisor, vs_manager, loader = initialize_system()

if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Sidebar ---
with st.sidebar:
    st.title("📊 System Stats")
    
    # DB Stats
    db_stats = get_db_stats()
    st.subheader("Relational Data (SQL)")
    st.info(f"Tables: {db_stats['table_count']}")
    with st.expander("View Tables"):
        for t in db_stats['tables']:
            st.text(f"• {t}")
            
    # Vector Stats
    vs_stats = vs_manager.get_stats()
    st.subheader("Knowledge Base (RAG)")
    st.success(f"Vectors: {vs_stats['total_vectors']}")
    
    # Document Manager
    st.subheader("📁 Documents")
    doc_stats = loader.get_stats()
    for f in doc_stats['files']:
        st.caption(f"📄 {f}")
        
    if st.button("🔄 Re-index Documents"):
        with st.spinner("Re-indexing..."):
            docs = loader.load_all()
            vs_manager.build_from_documents(docs)
            st.rerun()

    st.divider()
    if st.button("🗑️ Clear Chat Memory"):
        st.session_state.messages = []
        supervisor.memory.clear()
        st.rerun()

# --- Main Interface ---
st.title("🏢 Enterprise Knowledge Orchestrator")
st.markdown("##### *Advanced Multi-Agent Data Intelligence Platform*")

# Display Chat History
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "traces" in msg and msg["traces"]:
            with st.expander("🔍 Agent Thought Traces"):
                for trace in msg["traces"]:
                    st.markdown(f"**{trace['icon']} {trace['agent']}**")
                    st.caption(f"*Tool:* `{trace['tool']}`")
                    st.code(f"Input: {trace['input']}\nOutput: {trace['output']}", language="text")
                    st.divider()

# Chat Input
if prompt := st.chat_input("Ask about sales metrics, HR policies, or hybrid questions..."):
    # Add user message to UI
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate Response
    with st.chat_message("assistant"):
        with st.spinner("Orchestrating agents..."):
            try:
                result = supervisor.invoke(prompt)
                st.markdown(result["answer"])
                
                # Show traces
                if result["traces"]:
                    with st.expander("🔍 Agent Thought Traces", expanded=False):
                        for trace in result["traces"]:
                            st.markdown(f"**{trace['icon']} {trace['agent']}**")
                            st.caption(f"*Tool:* `{trace['tool']}`")
                            st.code(f"Input: {trace['input']}\nOutput: {trace['output']}", language="text")
                            st.divider()
                
                # Add assistant message to UI history
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result["answer"],
                    "traces": result["traces"]
                })
            except Exception as e:
                st.error(f"Routing Error: {e}")
                st.exception(e)
