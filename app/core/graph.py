from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from app.core.state import AgentState
from app.agents.supervisor import supervisor_node
from app.agents.search_agent import search_agent_node
from app.agents.db_agents import users_agent_node, orders_agent_node

# 1. Initialize Graph
builder = StateGraph(AgentState)

# 2. Add Nodes
builder.add_node("supervisor", supervisor_node)
builder.add_node("SearchAgent", search_agent_node)
builder.add_node("UsersAgent", users_agent_node)
builder.add_node("OrdersAgent", orders_agent_node)

# 3. Add Edges

# Start always goes to Supervisor
builder.add_edge(START, "supervisor")

# Supervisor decides where to go next
# The specific keys in 'path_map' match the Literal values in 'Route.next'
builder.add_conditional_edges(
    "supervisor",
    lambda state: state["next"],
    {
        "SearchAgent": "SearchAgent",
        "UsersAgent": "UsersAgent",
        "OrdersAgent": "OrdersAgent",
        "FINISH": END
    }
)

# Workers always report back to Supervisor (Enables Chaining)
builder.add_edge("SearchAgent", "supervisor")
builder.add_edge("UsersAgent", "supervisor")
builder.add_edge("OrdersAgent", "supervisor")

# 4. Compile
# Checkpointer for conversation memory
memory = MemorySaver()
graph = builder.compile(checkpointer=memory)
