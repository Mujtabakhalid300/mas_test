import json
import uuid
import time
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from langchain_core.messages import HumanMessage
from app.core.graph import graph

app = FastAPI(title="Multi-Agent System")

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatCompletionRequest(BaseModel):
    model: str = "default"
    messages: List[ChatMessage]
    stream: bool = False

def format_sse(content: str, finish_reason: str = None):
    """Format data as Server-Sent Event for OpenAI compatibility."""
    chunk = {
        "id": f"chatcmpl-{uuid.uuid4()}",
        "object": "chat.completion.chunk",
        "created": int(time.time()),
        "model": "gpt-oss-120b",
        "choices": [
            {
                "index": 0,
                "delta": {"content": content} if content else {},
                "finish_reason": finish_reason
            }
        ]
    }
    return f"data: {json.dumps(chunk)}\n\n"

async def event_generator(input_message: str, thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}
    
    # We want to stream events to capture agent switches and tokens
    # 'astream_events' yields granular execution details
    async for event in graph.astream_events({"messages": [HumanMessage(content=input_message)]}, config=config, version="v1"):
        kind = event["event"]
        name = event["name"]
        
        # 1. Agent Status Alerts
        # When we enter a specific agent node, we yield a system notification
        if kind == "on_chain_start" and name in ["SearchAgent", "UsersAgent", "OrdersAgent"]:
            alert_msg = f"\n\n> **System**: Handing off to {name}...\n\n"
            yield format_sse(alert_msg)
            
        # 2. LLM Token Streaming
        # We capture tokens from the 'chat_model' (the LLM)
        if kind == "on_chat_model_stream":
            # Check which node this comes from
            node_name = event.get("metadata", {}).get("langgraph_node", "")
            
            # Filter out Supervisor's JSON thinking to prevent artifacts in UI
            if node_name == "supervisor":
                continue
                
            content = event["data"]["chunk"].content
            if content:
                yield format_sse(content)
                
    yield format_sse(None, finish_reason="stop")
    yield "data: [DONE]\n\n"

@app.get("/v1/models")
async def list_models():
    """Return available models for OpenWebUI."""
    return {
        "object": "list",
        "data": [
            {
                "id": "multi-agent-system",
                "object": "model",
                "created": int(time.time()),
                "owned_by": "system"
            },
             {
                "id": "gpt-oss-120b", # Legacy ID as alias
                "object": "model",
                "created": int(time.time()),
                "owned_by": "system"
            }
        ]
    }

@app.post("/v1/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    # Extract last message
    user_input = request.messages[-1].content
    # Use a static thread_id for demo usage, or generate one per session if we tracked it.
    # For OpenWebUI, it's often stateless HTTP, so we generate a new thread_id or hash the conversation.
    # To keep context in this demo, let's use a fixed ID or rely on the fact that 
    # OpenWebUI functionality might vary. For a "Conversation" in OpenWebUI, we want persistence.
    # We'll generate a random UUID for this request -> Separate conversation support.
    # BUT, if we want multi-turn persistence, the client needs to send an ID. 
    # Standard OpenAI API doesn't pass 'thread_id'.
    # We will use a fixed ID for simplicity to show "Memory" working across calls if the user doesn't restart.
    # Or, preferably, use a single session for this demo.
    thread_id = "demo_thread"
    
    if request.stream:
        return StreamingResponse(event_generator(user_input, thread_id), media_type="text/event-stream")
    else:
        # Non-streaming fallback (invoke)
        config = {"configurable": {"thread_id": thread_id}}
        result = await graph.ainvoke({"messages": [HumanMessage(content=user_input)]}, config=config)
        last_msg = result["messages"][-1].content
        return {
            "id": f"chatcmpl-{uuid.uuid4()}",
            "object": "chat.completion",
            "created": int(time.time()),
            "choices": [{"message": {"role": "assistant", "content": last_msg}, "finish_reason": "stop"}]
        }
