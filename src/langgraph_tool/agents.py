"""Concrete multi-agent graph built on the state-machine runner."""

from __future__ import annotations

from .graph import END, Graph
from .state import AgentState
from .tools import ToolClient, ToolClientError


class AgentGraph:
    """Planner, tool, reviewer, and finalizer agents wired as a graph."""

    def __init__(self, tool_client: ToolClient) -> None:
        self._tool_client = tool_client
        self._graph = Graph[AgentState](entrypoint="planner")
        self._graph.add_node("planner", self._plan)
        self._graph.add_node("tool", self._use_tool)
        self._graph.add_node("reviewer", self._review)
        self._graph.add_node("finalizer", self._finalize)
        self._graph.add_edge("planner", "tool")
        self._graph.add_edge("tool", "reviewer")
        self._graph.add_conditional_edges("reviewer", self._route_after_review)
        self._graph.add_edge("finalizer", END)

    def run(self, task: str) -> AgentState:
        return self._graph.run(AgentState.start(task))

    def _plan(self, state: AgentState) -> AgentState:
        plan = (
            "normalize user task",
            "call external tool boundary",
            "review tool output",
            "produce final answer",
        )
        payload = {"task": state.task, "plan": list(plan)}
        return (
            state.with_updates(plan=plan, tool_payload=payload)
            .add_message("planner", "Created execution plan.")
        )

    def _use_tool(self, state: AgentState) -> AgentState:
        if state.tool_payload is None:
            return state.with_updates(error="planner did not create a tool payload")

        try:
            result = self._tool_client.execute("run", state.tool_payload)
        except ToolClientError as exc:
            return state.with_updates(error=str(exc)).add_message("tool", str(exc))

        return (
            state.with_updates(tool_result=result.data)
            .add_message("tool", f"Tool completed with status {result.status_code}.")
        )

    def _review(self, state: AgentState) -> AgentState:
        if state.error:
            return state.with_updates(approved=False).add_message("reviewer", state.error)
        if not state.tool_result:
            return (
                state.with_updates(approved=False, error="tool produced no result")
                .add_message("reviewer", "Tool produced no result.")
            )

        approved = bool(state.tool_result.get("ok", True))
        note = "Approved tool output." if approved else "Rejected tool output."
        return state.with_updates(approved=approved).add_message("reviewer", note)

    def _finalize(self, state: AgentState) -> AgentState:
        if state.error:
            answer = f"Unable to complete task: {state.error}"
        elif not state.approved:
            answer = "Unable to complete task: reviewer did not approve the tool output"
        else:
            summary = state.tool_result.get("summary") if state.tool_result else None
            answer = str(summary or "Task completed successfully.")

        return state.with_updates(final_answer=answer).add_message("finalizer", answer)

    @staticmethod
    def _route_after_review(state: AgentState) -> str:
        return "finalizer"
