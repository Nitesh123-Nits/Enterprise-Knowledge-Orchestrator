from agents.sql_agent import SQLSpecialistAgent
from agents.rag_agent import RAGSpecialistAgent

class AnalyticsAgent:
    """Hybrid agent that combines SQL and RAG outputs for complex queries."""

    def __init__(self, llm, sql_agent: SQLSpecialistAgent, rag_agent: RAGSpecialistAgent):
        self.llm = llm
        self.sql_agent = sql_agent
        self.rag_agent = rag_agent

    def query(self, question: str) -> dict:
        """Decomposes complex questions and merges insights from multiple sources."""
        
        # Step 1: Analyze how to decompose
        decomposition_prompt = f"""You are an Analytics Orchestrator. 
The user asked: "{question}"
To answer this, do I need quantitative data from the database (SQL), policy information (RAG), or BOTH?
If BOTH, explain what specific information I should ask each specialist.
Format your thought process clearly.
"""
        # (Internal thought process)
        
        # Step 2: Gather data (Sequential for simplicity/reliability in this demo)
        sql_res = self.sql_agent.query(question)
        rag_res = self.rag_agent.query(question)
        
        # Step 3: Merge and Synthesize
        merge_prompt = f"""You are an Enterprise Insights Expert. 
Combine the following data sources to provide a comprehensive answer to the user.

USER QUESTION: {question}

SQL SPECIALIST DATA:
{sql_res['answer']}

RAG SPECIALIST DATA:
{rag_res['answer']}

Synthesize these into a single, high-level professional response. 
If one source didn't provide useful info, focus on the other.
"""
        response = self.llm.invoke(merge_prompt)
        
        # Combine traces
        all_traces = sql_res['traces'] + rag_res['traces']
        all_traces.append({
            "agent": "Analytics Agent",
            "tool": "Synthesis",
            "input": "Merging SQL + RAG data",
            "output": "Successfully combined structured metrics with policy context.",
            "icon": "📊"
        })
        
        return {
            "answer": response.content,
            "traces": all_traces,
            "source": "analytics"
        }
