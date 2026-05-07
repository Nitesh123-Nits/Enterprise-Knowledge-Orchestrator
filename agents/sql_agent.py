from langgraph.prebuilt import create_react_agent
from langchain_core.messages import AIMessage, ToolMessage
from data.sql_toolkit import get_sql_toolkit


SYSTEM_PROMPT = """You are an expert SQL analyst for an enterprise company database.
You have access to a SQLite database with these tables:
- employees: employee records (name, email, department, role, salary, hire_date, manager_id)
- departments: department info (name, head, budget, location)
- sales: sales records (employee_id, product, client, amount, region, sale_date, status)
- projects: company projects (name, department, status, budget_allocated)
- project_assignments: who works on what project (project_id, employee_id, role_in_project, hours_per_week)
- performance_reviews: employee ratings (employee_id, reviewer_id, rating 1-5, review_period, comments)

Always inspect schema before querying. Write precise SQL. Provide clear, formatted answers.
When presenting numbers, use proper formatting (e.g., $45,000 not 45000).
"""


class SQLSpecialistAgent:
    """Wraps SQLDatabaseToolkit in a ReAct agent for structured data queries."""

    def __init__(self, llm):
        self.llm = llm
        _, self.tools = get_sql_toolkit(llm)
        self.agent = create_react_agent(llm, self.tools)

    def query(self, question: str, chat_history: list = None) -> dict:
        messages = [("system", SYSTEM_PROMPT), ("user", question)]
        response = self.agent.invoke({"messages": messages})
        return self._parse_response(response)

    def _parse_response(self, response: dict) -> dict:
        messages = response.get("messages", [])
        traces = []
        final_answer = ""
        for i, msg in enumerate(messages):
            if isinstance(msg, AIMessage):
                if msg.tool_calls:
                    for tc in msg.tool_calls:
                        obs = "..."
                        if i + 1 < len(messages) and isinstance(messages[i + 1], ToolMessage):
                            if messages[i + 1].tool_call_id == tc["id"]:
                                obs = messages[i + 1].content
                        traces.append({
                            "agent": "SQL Specialist",
                            "tool": tc["name"],
                            "input": str(tc["args"]),
                            "output": str(obs)[:800],
                            "icon": "🗃️"
                        })
                elif msg.content:
                    final_answer = msg.content
        return {"answer": final_answer, "traces": traces, "source": "sql"}
