from langgraph_tool import AgentGraph, ToolResult


class FakeToolClient:
    def __init__(self, result: ToolResult) -> None:
        self.result = result
        self.calls: list[tuple[str, dict[str, object]]] = []

    def execute(self, action: str, payload: dict[str, object]) -> ToolResult:
        self.calls.append((action, payload))
        return self.result


def test_agent_graph_runs_all_agents_and_returns_summary() -> None:
    client = FakeToolClient(ToolResult({"ok": True, "summary": "done"}, 200))
    graph = AgentGraph(client)

    state = graph.run("check inventory")

    assert state.final_answer == "done"
    assert state.approved is True
    assert client.calls == [
        (
            "run",
            {
                "task": "check inventory",
                "plan": [
                    "normalize user task",
                    "call external tool boundary",
                    "review tool output",
                    "produce final answer",
                ],
            },
        )
    ]
    assert [message.role for message in state.messages] == [
        "user",
        "planner",
        "tool",
        "reviewer",
        "finalizer",
    ]


def test_agent_graph_finalizes_rejected_tool_output() -> None:
    client = FakeToolClient(ToolResult({"ok": False}, 200))
    graph = AgentGraph(client)

    state = graph.run("validate release")

    assert state.approved is False
    assert state.final_answer == "Unable to complete task: reviewer did not approve the tool output"
