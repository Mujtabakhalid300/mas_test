from typing import Literal
import json
from pydantic import BaseModel, Field
from langchain_core.messages import SystemMessage
from app.core.llm import llm
from app.core.state import AgentState

# Define the routing structure for validation/schema
class Route(BaseModel):
    next: Literal["SearchAgent", "UsersAgent", "OrdersAgent", "FINISH"] = Field(
        ..., description="The next agent to route to, or FINISH if the user's request is satisfied."
    )

SYSTEM_PROMPT = """You are the Supervisor Agent. Route user queries to the appropriate worker.

Workers:
- SearchAgent: Searches internet (weather, news, tech). Use ONLY if DB lookup fails or query is clearly not about a local user.
- UsersAgent: Queries 'users' DB. PRIORITIZE this for ANY query about people/users.
- OrdersAgent: Queries 'orders' DB.

Output a JSON object with a single key "next".
allowed values: "SearchAgent", "UsersAgent", "OrdersAgent", "FINISH".

Logic:
1. If the user asks about a person/user, ALWAYS route to "UsersAgent" first.
2. If "UsersAgent" has already run and returned "No user found" (check history), THEN route to "SearchAgent".
3. Check history to avoid infinite loops (if agent repeated same result, FINISH).
4. If task done, "FINISH".
"""

async def supervisor_node(state: AgentState):
    messages = state["messages"]
    
    # Simple manual JSON prompting chain
    # We append the system prompt and the history
    prompt = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)
    
    response = await llm.ainvoke(prompt)
    content = response.content.strip()
    
    # Primitive parsing cleanup in case of markdown code blocks
    if "```json" in content:
        content = content.split("```json")[1].split("```")[0].strip()
    elif "```" in content:
        content = content.split("```")[1].split("```")[0].strip()
        
    try:
        data = json.loads(content)
        next_step = data.get("next", "FINISH")
    except Exception:
        # Fallback if JSON fails, default to simple keyword matching or FINISH
        print(f"DEBUG: Failed to parse JSON: {content}")
        if "Search" in content: next_step = "SearchAgent"
        elif "User" in content: next_step = "UsersAgent"
        elif "Order" in content: next_step = "OrdersAgent"
        else: next_step = "FINISH"
    
    return {"next": next_step}
