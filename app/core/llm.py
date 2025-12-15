import os
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

# Support both variable names just in case
api_key = os.getenv("GROK_API_KEY") or os.getenv("GROQ_API_KEY")
model_name = os.getenv("MODEL_NAME", "gpt-oss-120b")

if not api_key:
    # Fallback/Warning for development if key is missing
    print("WARNING: GROK_API_KEY not found in environment. LLM calls will fail unless mocked.")

llm = ChatGroq(model=model_name, api_key=api_key)
