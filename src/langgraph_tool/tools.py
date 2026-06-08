"""HTTPX-backed tool boundary for graph agents."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

import httpx


class ToolClientError(RuntimeError):
    """Raised when a tool boundary cannot return a valid result."""


@dataclass(frozen=True)
class ToolResult:
    """Normalized response from an external tool."""

    data: dict[str, Any]
    status_code: int


class ToolClient(Protocol):
    """Boundary protocol used by agent nodes."""

    def execute(self, action: str, payload: dict[str, Any]) -> ToolResult:
        """Execute an external tool action."""


class HttpToolClient:
    """Small HTTPX wrapper that keeps network behavior isolated and mockable."""

    def __init__(
        self,
        base_url: str,
        *,
        client: httpx.Client | None = None,
        timeout: float = 5.0,
    ) -> None:
        self._owns_client = client is None
        self._client = client or httpx.Client(base_url=base_url, timeout=timeout)

    def execute(self, action: str, payload: dict[str, Any]) -> ToolResult:
        try:
            response = self._client.post(f"/tools/{action}", json=payload)
            response.raise_for_status()
            body = response.json()
        except httpx.HTTPError as exc:
            raise ToolClientError(f"tool request failed: {exc}") from exc
        except ValueError as exc:
            raise ToolClientError("tool response was not valid JSON") from exc

        if not isinstance(body, dict):
            raise ToolClientError("tool response JSON must be an object")

        return ToolResult(data=body, status_code=response.status_code)

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> "HttpToolClient":
        return self

    def __exit__(self, *_exc_info: object) -> None:
        self.close()
