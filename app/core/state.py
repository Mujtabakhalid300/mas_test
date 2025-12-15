from typing import Annotated, Sequence, TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph import add_messages

class AgentState(TypedDict):
    # The 'add_messages' reducer ensures messages are appended to the history
    messages: Annotated[Sequence[BaseMessage], add_messages]
    # The 'next' field is used by the supervisor to route to the next agent
    next: str
