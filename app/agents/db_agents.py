from datetime import datetime
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import SystemMessage
from app.core.llm import llm
from app.tools.sql_tools import (
    get_all_users, 
    get_user_by_name, 
    get_user_by_id, 
    get_orders_by_user_id, 
    get_order_details
)

# Strict system prompts to prevent hallucination
USERS_PROMPT = """You are the Users DB Agent.
You can ONLY access user information (IDs, names, emails).
You DO NOT have access to orders.
If asked about orders, just find the user's ID/Info and return it, saying "I found the user [Name] with ID [ID]. Please check their orders."
"""

ORDERS_PROMPT = """You are the Orders DB Agent.
You can lookup orders given a user_id or order_id.
"""

users_agent_runnable = create_react_agent(
    llm, 
    tools=[get_all_users, get_user_by_name, get_user_by_id],
    prompt=SystemMessage(content=USERS_PROMPT)
)

orders_agent_runnable = create_react_agent(
    llm, 
    tools=[get_orders_by_user_id, get_order_details],
    prompt=SystemMessage(content=ORDERS_PROMPT)
)

# Wrapper nodes to be used in the graph
async def users_agent_node(state):
    # We invoke the agent with the internal messages
    result = await users_agent_runnable.ainvoke(state)
    # create_react_agent returns a dictionary with 'messages'
    # We want to return the last message (the final answer) back to the main state
    # However, create_react_agent handles message appending.
    # We just need to return the update.
    return {"messages": result["messages"]}

async def orders_agent_node(state):
    result = await orders_agent_runnable.ainvoke(state)
    return {"messages": result["messages"]}
