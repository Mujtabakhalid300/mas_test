import asyncio
from langchain_core.messages import HumanMessage
from app.core.graph import graph

async def run_cli():
    print("Welcome to the Multi-Agent System CLI!")
    print("Types 'q' to quit.")
    thread_id = "cli_thread"
    config = {"configurable": {"thread_id": thread_id}}
    
    while True:
        user_input = input("\nUser: ")
        if user_input.lower() in ["q", "quit", "exit"]:
            break
            
        print("\nAssistant:", end=" ", flush=True)
        
        # Helper to detect agent switches
        current_agent = None
        
        # Stream events
        async for event in graph.astream_events({"messages": [HumanMessage(content=user_input)]}, config=config, version="v1"):
            kind = event["event"]
            name = event["name"]
            
            # Agent Switch Alert
            if kind == "on_chain_start" and name in ["SearchAgent", "UsersAgent", "OrdersAgent"]:
                print(f"\n[System: {name} is working...]", end="\n", flush=True)
                
            # Content
            if kind == "on_chat_model_stream":
                content = event["data"]["chunk"].content
                if content:
                    print(content, end="", flush=True)
        print() # Newline

if __name__ == "__main__":
    asyncio.run(run_cli())
