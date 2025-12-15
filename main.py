import argparse
import asyncio
from app.interfaces.cli import run_cli

def start_server():
    import uvicorn
    print("Starting Server on http://0.0.0.0:8000")
    uvicorn.run("app.server.api_server:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the Multi-Agent System")
    parser.add_argument("mode", choices=["cli", "server"], help="Mode to run: 'cli' or 'server'")
    
    args = parser.parse_args()
    
    if args.mode == "cli":
        asyncio.run(run_cli())
    elif args.mode == "server":
        start_server()
