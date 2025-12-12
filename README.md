# DeepAgents API

Minimal FastAPI + LangChain/LangGraph setup that wires a DeepAgents-based agent with two subagents (to-do manager and filesystem helper). It can run locally or inside Docker, talking to Ollama or OpenAI models.

## Requirements
- Docker + docker-compose (for containerized run)
- Python 3.12 (for local run)
- An LLM provider:
  - Ollama reachable at `OLLAMA_BASE_URL` (default `http://localhost:11434`) with the model set in `AGENT_MODEL` (e.g., `qwen3:8b`, `gpt-oss`)
  - Optional: OpenAI key if `GPT_MODE=1`

## Quickstart (Docker)
1) Add a `.env` at repo root (example below). Ensure the Ollama model is pulled on the host.
2) Build and start:
   ```bash
   docker-compose build api
   docker-compose up api
   ```
   The container mounts `api/src` into `/app` for live code edits. Ports exposed: `8000` (app) and `5678` (debugpy).
3) Exec into the container to run your app/agent, e.g.:
   ```bash
   docker exec -it deepagents-api-1 bash
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

## Environment variables
- `AGENT_MODEL` (default `qwen3:8b`): Ollama model name.
- `OLLAMA_BASE_URL` (default `http://localhost:11434`): Ollama endpoint reachable from the container.
- `OLLAMA_API_KEY` (optional): Bearer token if your Ollama server requires auth.
- `GPT_MODE` (0/1): When `1`, use OpenAI instead of Ollama.
- `GPT_MODEL` (default `gpt-4o-nano`): OpenAI model name.
- `GPT_TEMPERATURE` (default `0`): OpenAI temperature.
- `OPENAI_API_KEY`: Required when `GPT_MODE=1`.

Example `.env`:
```env
AGENT_MODEL=gpt-oss
OLLAMA_BASE_URL=http://host.docker.internal:11434
# OLLAMA_API_KEY=your_token_if_needed
GPT_MODE=0
```

## Local (no Docker)
```bash
cd api
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install .
pip install deepagents
uvicorn main:app --host 0.0.0.0 --port 8000
```

## Agent wiring (summary)
- Entry point: `api/src/agents/deepagent.py` constructs a DeepAgent with two subagents:
  - `todo_agent`: manages tasks via to-do list.
  - `file_agent`: can read/write files via `FilesystemBackend` sandboxed under `./agent_data` with `virtual_mode=True`.
- Default prompt in the sample script performs NER and logs thinking into `/memories/thinking.txt` inside the sandbox.

## Project structure
```
├─ docker-compose.yml
├─ api
│  ├─ Dockerfile
│  ├─ pyproject.toml
│  └─ src
│     └─ agents
│        └─ deepagent.py
└─ .env (you create)
```

## Troubleshooting
- **403 / Model not found**: Ensure `AGENT_MODEL` exists on the Ollama server and that the container can reach `OLLAMA_BASE_URL` (use `host.docker.internal` on macOS/Windows; on Linux, pass host IP or run Ollama inside the container). If auth is needed, set `OLLAMA_API_KEY`.
- **Path access**: Filesystem is sandboxed under `./agent_data` when `virtual_mode=True`; paths outside are normalized into that root.
- **Live code not updating**: The compose file mounts `api/src` to `/app`; restart the process inside the container after edits.

## Dev tips
- Optional dev deps: `pip install .[dev]` to get `black` and `flake8`.
- Keep secrets in `.env` and never commit them.
