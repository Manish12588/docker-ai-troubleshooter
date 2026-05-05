"""
Docker Troubleshooter Agent — an AI agent that diagnoses Docker issues on its own.
Run: python3 docker-ai-troubleshooter/agent.py
"""
import warnings
warnings.filterwarnings("ignore")

import subprocess
from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langchain.agents import create_agent as create_react_agent
from langchain_core.messages import AIMessage

@tool
def list_containers() -> str:
    """List all Docker containers (running and stopped)."""
    result = subprocess.run(["docker", "ps", "-a"], capture_output=True, text=True)
    return result.stdout or result.stderr


@tool
def get_logs(container_name: str) -> str:
    """Get the last 50 lines of logs from a Docker container."""
    result = subprocess.run(
        ["docker", "logs", "--tail", "50", container_name],
        capture_output=True, text=True,
    )
    return result.stdout + result.stderr


@tool
def inspect_container(container_name: str) -> str:
    """Get detailed info about a Docker container (state, config, network)."""
    result = subprocess.run(
        ["docker", "inspect", container_name],
        capture_output=True, text=True,
    )
    return result.stdout or result.stderr

@tool
def restart_container(container_name: str) -> str:
    """Restart the stopped container (Using container_name)."""
    result = subprocess.run(
        ["docker", "start", container_name],
        capture_output=True, text=True,
    )
    return result.stdout or result.stderr

@tool
def stop_container(container_name: str) -> str:
    """Stop the container (Using container_name)."""
    result = subprocess.run(
        ["docker", "stop", container_name],
        capture_output=True, text=True,
    )
    return result.stdout or result.stderr


def main():
    llm = ChatOllama(model="qwen2.5:latest", temperature=0)
    tools = [list_containers, get_logs, inspect_container, restart_container, stop_container]
    agent = create_react_agent(llm, tools)

    print("\nDocker Troubleshooter Agent")
    print("-" * 30)
    print("Ask me about your Docker containers. Type 'quit' or 'bye' to exit.\n")

    while True:
        question = input("> ").strip()
        if question.lower() in ("quit", "exit", "q", "bye"):
            break
        if not question:
            continue

        print("\nThinking...\n")
        result = agent.invoke({"messages": [("user", question)]})

        for msg in reversed(result['messages']):
            if isinstance(msg, AIMessage) and msg.content:
                print(msg.content + "\n")
                break

if __name__ == "__main__":
    main()