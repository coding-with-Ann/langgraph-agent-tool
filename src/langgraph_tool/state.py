"""State primitives shared by graph nodes."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Any, Literal

Role = Literal["user", "planner", "tool", "reviewer", "finalizer", "system"]


@dataclass(frozen=True)
class Message:
    """A single immutable state-machine message."""

    role: Role
    content: str


@dataclass(frozen=True)
class AgentState:
    """State passed between multi-agent graph nodes."""

    task: str
    messages: tuple[Message, ...] = field(default_factory=tuple)
    plan: tuple[str, ...] = field(default_factory=tuple)
    tool_payload: dict[str, Any] | None = None
    tool_result: dict[str, Any] | None = None
    approved: bool = False
    final_answer: str | None = None
    error: str | None = None

    @classmethod
    def start(cls, task: str) -> "AgentState":
        normalized = task.strip()
        if not normalized:
            raise ValueError("task must not be empty")
        return cls(task=normalized, messages=(Message("user", normalized),))

    def add_message(self, role: Role, content: str) -> "AgentState":
        return replace(self, messages=(*self.messages, Message(role, content)))

    def with_updates(self, **updates: Any) -> "AgentState":
        return replace(self, **updates)
