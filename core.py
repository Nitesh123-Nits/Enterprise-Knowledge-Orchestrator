import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langgraph.prebuilt import create_react_agent
from langchain_community.utilities.sql_database import SQLDatabase
from langchain_community.agent_toolkits.sql.toolkit import SQLDatabaseToolkit
from langchain_community.vectorstores import FAISS
from langchain_core.tools import tool
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Load environment variables
load_dotenv()

# --- 1. Set up the SQL Tool ---
db_path = os.path.join(os.path.dirname(__file__), 'database', 'enterprise_data.db')
db = SQLDatabase.from_uri(f"sqlite:///{db_path}")

# Initialize LLM
llm = ChatGoogleGenerativeAI(model="gemini-flash-latest", temperature=0.0)

# The SQLDatabaseToolkit provides built-in tools for listing tables, querying, and checking schema.
sql_toolkit = SQLDatabaseToolkit(db=db, llm=llm)
sql_tools = sql_toolkit.get_tools()

# --- 2. Set up the RAG Tool ---
# We will create a dummy HR policy document in memory for demonstration.
hr_policy_text = """
ENTERPRISE HR POLICY 2026:
1. Remote Work: Employees are allowed up to 3 days of remote work per week.
2. Paid Time Off (PTO): All full-time employees receive 20 days of PTO per year. 
   Unused PTO does not roll over to the next year.
3. Expense Reimbursement: All sales-related travel expenses must be submitted within 30 days.
   Meals are covered up to $50 per day.
4. Promotion Cycle: Performance reviews occur every December. Promotions take effect in February.
"""

text_splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=50)
chunks = text_splitter.create_documents([hr_policy_text])

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-2")
# Iterate to avoid batching bug
vectorstore = FAISS.from_documents([chunks[0]], embeddings)
for i in range(1, len(chunks)):
    vectorstore.add_documents([chunks[i]])

retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

@tool
def search_hr_policies(query: str) -> str:
    """
    Use this tool to answer any questions regarding HR policies, remote work, PTO, 
    reimbursements, or company rules. 
    Input should be a search query.
    """
    docs = retriever.invoke(query)
    return "\n\n".join(doc.page_content for doc in docs)

# --- 3. Build the Master Orchestrator Agent ---
class EnterpriseOrchestrator:
    def __init__(self):
        # Combine SQL tools and RAG tools into one massive toolkit
        self.all_tools = sql_tools + [search_hr_policies]
        
        # We use gemini-1.5-pro if possible for highly complex routing, falling back to flash
        self.orchestrator_llm = ChatGoogleGenerativeAI(model="gemini-flash-latest", temperature=0.0)
        
        # Create the unified ReAct Agent
        self.agent = create_react_agent(self.orchestrator_llm, self.all_tools)

    def run_query(self, user_query: str):
        """Executes a query by automatically routing to SQL, RAG, or both."""
        system_prompt = """You are an Enterprise Knowledge Orchestrator. 
        You have access to a SQL database containing Employee and Sales data, and a Vector DB containing HR Policies.
        Analyze the user's question. Use the SQL tools for quantitative data and the search_hr_policies tool for rules."""
        
        # We prepend a system instruction to guide its behavior
        messages = [
            ("system", system_prompt),
            ("user", user_query)
        ]
        
        response = self.agent.invoke({"messages": messages})
        return response
