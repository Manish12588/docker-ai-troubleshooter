# 🐳 Docker Troubleshooter Agent

An AI agent that **autonomously diagnoses and fixes Docker container issues** using natural language. Instead of manually running `docker ps`, `docker logs`, and `docker inspect` — just ask it in plain English.

Built with **LangChain + Ollama (Qwen2.5)** — runs 100% locally, no API keys needed.

---

## 💡 What makes this an agent (not just a chatbot)?

| Chatbot | Agent |
|---|---|
| Answers from training data | Takes real actions on your system |
| One response per question | Reasons → Acts → Observes → Repeats |
| No tool access | Calls Docker CLI commands autonomously |

This agent uses the **ReAct pattern** (Reason + Act):

```
You:   "Why is my container crashing?"

Agent: Thought  → "I should list all containers first"
       Action   → calls list_containers()
       Observed → "broken-app exited with code 1"
       Thought  → "I should check the logs"
       Action   → calls get_logs("broken-app")
       Observed → "OOMKilled: out of memory"
       Answer   → "Your container is crashing due to memory limits..."
```

---

## 🛠️ Available tools

| Tool | What it does | Docker command |
|---|---|---|
| `list_containers` | List all containers (running + stopped) | `docker ps -a` |
| `get_logs` | Fetch last 50 lines of container logs | `docker logs --tail 50` |
| `inspect_container` | Full container details (state, config, network) | `docker inspect` |
| `restart_container` | Start a stopped container | `docker start` |
| `stop_container` | Stop a running container | `docker stop` |

---

## ⚙️ Prerequisites

Before running, make sure you have:

- **Python 3.10+**
- **Docker** installed and running
- **Ollama** installed — [download here](https://ollama.com/download)

Pull the model:

```bash
ollama pull qwen2.5:latest
```

Verify Ollama is running:

```bash
ollama list
```

---

## 🚀 Installation

```bash
# 1. Clone the repository
git clone https://github.com/Manish12588/docker-ai-troubleshooter.git
cd docker-ai-troubleshooter

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate        # Linux / macOS
# venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt
```

---

## ▶️ Running the agent

```bash
python agent.py
```

Expected output:

```
Docker Troubleshooter Agent
------------------------------
Ask me about your Docker containers. Type 'quit' or 'bye' to exit.

>
```

Type `quit`, `exit`, or `bye` to stop.

---

## 🧪 Testing the agent

### Step 1 — Create a broken container to diagnose

```bash
docker run -d --name broken-app nginx:alpine sh -c "echo 'app starting...' && sleep 2 && exit 1"
```

This container starts and immediately crashes — perfect for testing.

### Step 2 — Run the agent and try these prompts

**Basic queries:**
```
> what containers are running?
> show me all containers including stopped ones
> how many containers do I have?
```

**Diagnosis prompts:**
```
> why is broken-app crashing?
> show me the logs for broken-app
> inspect the broken-app container and tell me what's wrong
```

**Action prompts:**
```
> stop the broken-app container
> restart the broken-app container
> which containers have exited?
```

**Multi-step reasoning (the agent's strength):**
```
> check all my stopped containers and tell me why they stopped
> find any crashed containers and show me their logs
```

### Step 3 — Clean up

```bash
docker rm -f broken-app
```

---

## 📁 Project structure

```
docker-ai-troubleshooter/
├── agent.py          # Agent + tools + conversation loop
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

---

## 📦 Dependencies

```
langchain-ollama    # ChatOllama — runs Ollama models in LangChain
langchain           # create_agent — agent framework
langchain-core      # @tool decorator, AIMessage
langgraph           # ReAct loop execution engine
```

> **Note:** Ollama itself is not a pip package — install it separately from [ollama.com](https://ollama.com/download).

---

## 🧠 How it works (under the hood)

```
User prompt
    └─► LangChain Agent (Qwen2.5 via Ollama)
              └─► Selects tool based on docstring descriptions
                        └─► Executes Docker CLI via subprocess
                                  └─► Returns output back to LLM
                                            └─► LLM reasons and responds
```

The `@tool` decorator is the key — the docstring of each function becomes the tool's description. The LLM reads these descriptions to decide which tool to call and with what arguments.

```python
@tool
def get_logs(container_name: str) -> str:
    """Get the last 50 lines of logs from a Docker container."""
    ...
```

The LLM never sees the code — only the description. Write clear docstrings, get smarter tool selection.

---

## 🤝 Contributing

Pull requests are welcome. To add a new Docker tool:

1. Define a function with `@tool` decorator
2. Write a clear docstring — this is what the LLM reads
3. Add it to the `tools` list in `main()`

---