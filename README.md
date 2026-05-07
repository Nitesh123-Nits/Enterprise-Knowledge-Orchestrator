# 🏢 Enterprise Knowledge Orchestrator (EKO) v2.0

![Theme](https://img.shields.io/badge/Theme-Teal%20%26%20Dark%20Slate-20968b?style=for-the-badge)
![Stack](https://img.shields.io/badge/Stack-React%20%7C%20FastAPI%20%7C%20LangGraph-blue?style=for-the-badge)

A production-grade, agentic AI platform that bridges the gap between **Structured Relational Data** (SQL) and **Unstructured Policy Documentation** (RAG). Built with a premium React frontend and a high-performance FastAPI backend.

---

## 🌟 Modern AI Architecture

In complex enterprise environments, intelligence is often siloed. EKO breaks these siloes by using an autonomous **Supervisor Agent** (powered by LangGraph) that dynamically routes queries between specialized agents.

### 🧠 The Intelligence Tier
- **Supervisor Agent**: The orchestrator. Parses user intent and delegates tasks to specialized nodes.
- **SQL Specialist**: Autonomously interacts with relational schemas to perform complex aggregations and data retrieval.
- **RAG Specialist**: Uses semantic similarity search (FAISS) to extract granular details from enterprise policy documents (PDFs/TXTs).
- **Analytics Agent**: Performs hybrid reasoning by combining data from both SQL and RAG tiers to answer multi-dimensional business questions.

---

## 💻 Premium Full-Stack Experience

### 🎨 Frontend (React + Tailwind)
- **Command Center**: A sleek, dark-mode interface with glassmorphism effects and Framer Motion animations.
- **Orchestration Trace Inspector**: Real-time visualization of the agent's "Thought Chain"—see exactly which SQL queries were run and which document chunks were retrieved.
- **Database Manager**: Full CRUD interface for managing the underlying SQLite enterprise data.
- **Knowledge Matrix**: Drag-and-drop document upload with automatic vector indexing.

### ⚡ Backend (FastAPI + LangChain)
- **Asynchronous Execution**: High-concurrency agentic workflows.
- **LangGraph Flows**: State-managed agent transitions replacing legacy linear chains.
- **Vector Storage**: Local-first FAISS indexing for ultra-fast semantic retrieval.

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.9+
- Node.js & npm
- Google Gemini API Key

### 2. Backend Setup
```bash
cd enterprise-knowledge-orchestrator
# Create .env and add GOOGLE_API_KEY
python -m venv venv
source venv/bin/activate  # Or venv\Scripts\activate on Windows
pip install -r requirements.txt
python database/setup_db.py  # Initialize mock data
python server.py             # Starts FastAPI on port 8000
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev                 # Starts Vite on port 5173
```

---

## 📂 Project Structure

```text
├── agents/              # LangGraph Agent nodes (SQL, RAG, Analytics)
├── core/                # LLM configuration and Memory systems
├── data/                # Vector store and SQL toolkit logic
├── database/            # SQLite setup and mock data injection
├── documents/           # Source files for the Knowledge Matrix
├── frontend/            # React + Tailwind Source
│   ├── src/App.jsx      # Main UI Logic
│   └── tailwind.config  # Custom Teal & Dark Slate Theme
└── server.py            # Main FastAPI Entry Point
```

---

## 🧪 Hybrid Intelligence Examples

EKO excels at queries that require "joining" documents with databases:

> *"Who is our top salesperson this quarter, and what is the maximum they can spend on a client dinner according to the 2026 expense policy?"*
- **SQL Agent**: Finds the top performer by summing sales records.
- **RAG Agent**: Finds the $150 limit in `expense_guidelines.txt`.
- **Analytics Agent**: Merges the findings into a coherent business response.

---

## 🛡️ Security & Scalability
- **Data Privacy**: Local vector store and local SQLite database ensures sensitive data stays in your environment.
- **Extensible Agents**: Add new tools or agents (e.g., Jira, Slack, Salesforce) by simply defining new nodes in the LangGraph supervisor.

---
Built with ❤️ for Advanced Agentic Coding.
