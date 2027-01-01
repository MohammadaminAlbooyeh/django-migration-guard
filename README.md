# agent-gate

Human approval and cost limits for AI agent tool calls, built with FastAPI and MCP.

Agents are useful until they do something you did not expect. agent-gate puts a gateway between the agent and its tools, so sensitive actions can wait for a person and spending can be capped.

## What is included
- A tool gateway that every tool call goes through
- An approval flow for sensitive actions
- A cost controller for LLM usage
- A demo LLM, so you can try it without an API key
- An MCP server with an example tool

## Quick start
    git clone https://github.com/<your-user>/agent-gate.git
    cd agent-gate
    cp .env.example .env
    docker compose -f docker/docker-compose.yml up --build

## Try it
Ask for something and require approval:

    curl -X POST localhost:8000/api/v1/agent/execute \
      -H "X-API-Key: demo-agent-key" -H "Content-Type: application/json" \
      -d '{"query": "what is 6 * 7", "require_approval": true}'

The response has an `approval_request_id` and nothing has run yet. Approve it with the other key:

    curl -X POST localhost:8000/api/v1/approval/requests/<id>/approve \
      -H "X-API-Key: demo-approver-key"

API docs are at http://localhost:8000/docs.

## How it decides
- Only tools listed in `SAFE_TOOLS` (`src/services/tool_gateway.py`) run at once. A tool you add needs approval until you list it there.
- The cost controller rejects a request whose estimated tokens exceed `MAX_TOKENS_PER_REQUEST`. It limits each request, not total spending.
- The demo LLM only understands arithmetic. To use a real model, replace `choose_tool()` in `src/services/demo_llm.py`.

## MCP server
With the stack running:

    docker compose -f docker/docker-compose.yml exec -T api python -m src.mcp_server

Requests held by the MCP server are approved through the same API.

## Development
    python -m venv .venv && source .venv/bin/activate
    pip install -e ".[dev]"
    pytest

## Full version
The full template adds more agents and tools, background tasks, caching, memory, migrations, metrics, rate limiting, evals and a larger test suite: <payment link>

## License
MIT
