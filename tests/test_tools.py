import httpx
import pytest

from langgraph_tool import HttpToolClient, ToolClientError


def test_http_tool_client_posts_to_action_boundary() -> None:
    seen: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["method"] = request.method
        seen["path"] = request.url.path
        seen["body"] = request.read()
        return httpx.Response(200, json={"ok": True, "summary": "ready"})

    transport = httpx.MockTransport(handler)
    client = httpx.Client(base_url="https://tools.test", transport=transport)
    tool = HttpToolClient("https://tools.test", client=client)

    result = tool.execute("run", {"task": "ship"})

    assert result.status_code == 200
    assert result.data == {"ok": True, "summary": "ready"}
    assert seen["method"] == "POST"
    assert seen["path"] == "/tools/run"
    assert seen["body"] == b'{"task":"ship"}'


def test_http_tool_client_wraps_http_errors() -> None:
    transport = httpx.MockTransport(lambda _request: httpx.Response(503))
    client = httpx.Client(base_url="https://tools.test", transport=transport)
    tool = HttpToolClient("https://tools.test", client=client)

    with pytest.raises(ToolClientError, match="tool request failed"):
        tool.execute("run", {"task": "ship"})


def test_http_tool_client_rejects_non_object_json() -> None:
    transport = httpx.MockTransport(lambda _request: httpx.Response(200, json=[]))
    client = httpx.Client(base_url="https://tools.test", transport=transport)
    tool = HttpToolClient("https://tools.test", client=client)

    with pytest.raises(ToolClientError, match="must be an object"):
        tool.execute("run", {"task": "ship"})
