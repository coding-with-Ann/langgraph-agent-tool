# LangGraph-Style Multi-Agent Tool

A production-ready Python project that demonstrates a small multi-agent state-machine graph with explicit HTTPX network boundaries.

The package exposes:

- A typed state object for task execution.
- A deterministic graph runner with LangGraph-style nodes and conditional routing.
- Agent nodes for planning, tool execution, review, and finalization.
- An `httpx.Client` boundary that can be mocked in tests.

## Install

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run Tests

```bash
pytest
```

## Example

```python
from langgraph_tool import AgentGraph, HttpToolClient

client = HttpToolClient(base_url="https://example.com")
graph = AgentGraph(tool_client=client)

result = graph.run("summarize account status")
print(result.final_answer)
```

Tests mock the HTTPX transport and do not perform real network calls.
