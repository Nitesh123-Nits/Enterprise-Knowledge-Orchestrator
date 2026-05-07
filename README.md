# 🏢 Enterprise Data & Knowledge Orchestrator

This is a senior-level LangChain/LangGraph application demonstrating **Advanced Agentic Routing** and **Hybrid Data Retrieval**. 

## 🌟 Architecture Overview

In a real-world enterprise, data doesn't live in just one place. It exists in structured SQL databases (employee records, sales metrics, financial data) and unstructured document stores (PDFs, HR manuals, technical docs). 

This project bridges that gap by using a **LangGraph ReAct Agent** as an intelligent orchestrator.

### 🧠 The Brain (Orchestrator Agent)
The core of this application is a tool-calling ReAct agent powered by `gemini-flash-latest`. When a user asks a question, the agent does not guess. It parses the intent, selects the appropriate tool, queries the underlying database, interprets the result, and synthesizes a final answer.

### 🛠️ The Tools
1. **SQL Database Agent Toolkit (`langchain_community.agent_toolkits.sql`)**
   * Connects to a local SQLite database (`enterprise_data.db`).
   * The Agent can autonomously run `SHOW TABLES`, read schemas, and execute `SELECT` queries to calculate sales, find employees, and aggregate data.
2. **HR Policy Vector Store (FAISS RAG Toolkit)**
   * Simulates an enterprise document management system.
   * Text is split using `RecursiveCharacterTextSplitter`, embedded using Google's `gemini-embedding-2`, and stored in a FAISS vector database.
   * The agent uses semantic similarity search to extract company rules and policies.

## 🚀 Why this is a Senior-Level Showcase
Most AI projects are simple "wrappers" around an LLM API. This project demonstrates:
* **Complex Decision Making**: The agent dynamically decides whether to write SQL, perform vector searches, or do *both sequentially* to answer complex prompts.
* **Data Engineering**: Integration with `SQLAlchemy` for relational data.
* **Modern Frameworks**: Utilizes `langgraph.prebuilt.create_react_agent`, which is the industry standard for stateful AI workflows, replacing the deprecated `AgentExecutor`.
* **Security & Transparency**: The Streamlit UI exposes the agent's internal "Thought Traces", showing exactly which SQL queries it ran and which RAG vectors it retrieved.

## 📁 Project Structure
* `database/setup_db.py`: A script that creates the `enterprise_data.db` SQLite database and injects mock sales/employee data.
* `core.py`: The backend engine. Defines the FAISS Vector DB, the SQL toolkit, and builds the LangGraph ReAct agent.
* `app.py`: The Streamlit frontend providing the chat interface and the trace expander UI.
* `.env`: Environment variables (`GOOGLE_API_KEY`).
* `requirements.txt`: Python dependencies.

## 💻 How to Run
1. Navigate to the project directory:
   ```bash
   cd enterprise-knowledge-orchestrator
   ```
2. Initialize the SQLite Database:
   ```bash
   python database/setup_db.py
   ```
3. Run the Streamlit Application:
   ```bash
   streamlit run app.py
   ```

## 🧪 Example Prompts to Test
Try asking questions that require merging both data sources to see the orchestrator shine:
* *"Who is our top salesperson and what is the maximum amount they can expense for meals while traveling?"* (Requires SQL for sales + RAG for expense policy).
* *"How many employees are in the Sales department, and how many days of remote work are they allowed?"* (Requires SQL for employee count + RAG for remote policy).
