"""Minimal LangGraph-style state-machine runner."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Generic, TypeVar

StateT = TypeVar("StateT")
Node = Callable[[StateT], StateT]
Router = Callable[[StateT], str]

END = "__end__"


class GraphError(RuntimeError):
    """Raised when a graph is malformed or cannot complete."""


@dataclass
class Graph(Generic[StateT]):
    """Directed state graph with node functions and conditional routing."""

    entrypoint: str
    max_steps: int = 20
    _nodes: dict[str, Node[StateT]] = field(default_factory=dict)
    _edges: dict[str, str] = field(default_factory=dict)
    _routers: dict[str, Router[StateT]] = field(default_factory=dict)

    def add_node(self, name: str, node: Node[StateT]) -> None:
        self._nodes[name] = node

    def add_edge(self, source: str, target: str) -> None:
        self._edges[source] = target

    def add_conditional_edges(self, source: str, router: Router[StateT]) -> None:
        self._routers[source] = router

    def run(self, state: StateT) -> StateT:
        current = self.entrypoint

        for _ in range(self.max_steps):
            if current == END:
                return state

            try:
                node = self._nodes[current]
            except KeyError as exc:
                raise GraphError(f"missing node: {current}") from exc

            state = node(state)
            current = self._next_node(current, state)

        raise GraphError(f"graph exceeded max_steps={self.max_steps}")

    def _next_node(self, current: str, state: StateT) -> str:
        if current in self._routers:
            return self._routers[current](state)
        return self._edges.get(current, END)
