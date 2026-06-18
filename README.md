# CausalAgentSwarm

FastAPI service skeleton for a LangGraph multi-agent swarm.

## Structure

- `app/main.py` creates the FastAPI app and enables CORS.
- `app/api/endpoints.py` contains the SSE route at `GET /api/investigate`.
- `app/agents/` contains LangGraph-style swarm state, graph, orchestration, and worker factory stubs.
- `app/services/search_service.py` wraps Tavily search.
- `app/core/config.py` loads environment settings through Pydantic.

## Run

```bash
cd CausalAgentSwarm
python -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn pydantic pydantic-settings tavily-python
uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/health
http://127.0.0.1:8000/docs
```

SSE test:

```text
http://127.0.0.1:8000/api/investigate?query=example%20research%20question
```

Set credentials in `.env`:

```env
TAVILY_API_KEY=
OPENAI_API_KEY=
```
