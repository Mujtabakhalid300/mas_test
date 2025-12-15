from app.core.llm import llm
from langchain_core.messages import HumanMessage

print("Testing LLM Connection...")
try:
    resp = llm.invoke([HumanMessage(content="Hello")])
    print(f"Response: {resp.content}")
except Exception as e:
    print(f"Error: {e}")
