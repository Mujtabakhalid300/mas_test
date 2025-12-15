from langgraph.prebuilt import create_react_agent
from langchain_core.messages import SystemMessage
from app.core.llm import llm
from app.tools.search_tools import tavily_search

search_agent_runnable = create_react_agent(
    llm, 
    tools=[tavily_search],
    prompt=SystemMessage(content="You are the Search Agent. Use the search tool to find information.")
)

async def search_agent_node(state):
    result = await search_agent_runnable.ainvoke(state)
    return {"messages": result["messages"]}
