import json
from agents.sql_agent import SQLSpecialistAgent
from agents.rag_agent import RAGSpecialistAgent
from agents.analytics_agent import AnalyticsAgent
from core.memory import ConversationMemory

class SupervisorAgent:
    """The master router that classifies intent and delegates to specialized agents."""

    def __init__(self, llm, sql_agent, rag_agent, analytics_agent, memory: ConversationMemory):
        self.llm = llm
        self.sql_agent = sql_agent
        self.rag_agent = rag_agent
        self.analytics_agent = analytics_agent
        self.memory = memory

    def invoke(self, query: str) -> dict:
        """Processes a user query by routing to the correct agent."""
        
        # 1. Classify Intent
        classification_prompt = f"""You are an Enterprise Routing Supervisor.
Classify the following user query into one of these categories:
1. "sql_query": Quantitative questions about employees, sales, projects, or performance (numbers, lists, aggregates).
2. "knowledge_query": Questions about company policies, rules, HR guidelines, or remote work.
3. "hybrid_query": Complex questions requiring both data (SQL) and rules (RAG).
4. "general": Greetings or general conversation.

QUERY: "{query}"

Return ONLY a JSON object: {{"category": "category_name", "reason": "short reason"}}
"""
        raw_classification = self.llm.invoke(classification_prompt)
        try:
            # Clean possible markdown formatting
            clean_json = raw_classification.content.replace("```json", "").replace("```", "").strip()
            classification = json.loads(clean_json)
        except:
            classification = {"category": "hybrid_query", "reason": "Fallback to hybrid for safety"}

        category = classification["category"]
        
        # 2. Delegate
        if category == "sql_query":
            result = self.sql_agent.query(query)
        elif category == "knowledge_query":
            result = self.rag_agent.query(query)
        elif category == "hybrid_query":
            result = self.analytics_agent.query(query)
        else:
            # General greeting/chat
            res_content = self.llm.invoke(f"Greet the user professionally. They said: {query}")
            result = {
                "answer": res_content.content,
                "traces": [{"agent": "Supervisor", "tool": "Chat", "input": query, "output": "General response", "icon": "🧠"}],
                "source": "supervisor"
            }

        # 3. Add to memory
        self.memory.add("user", query)
        self.memory.add("assistant", result["answer"])
        
        return result
