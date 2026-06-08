import pytest

from langgraph_tool.graph import END, Graph, GraphError


def test_graph_runs_nodes_until_end() -> None:
    graph = Graph[int](entrypoint="one")
    graph.add_node("one", lambda state: state + 1)
    graph.add_node("two", lambda state: state * 3)
    graph.add_edge("one", "two")
    graph.add_edge("two", END)

    assert graph.run(2) == 9


def test_graph_raises_for_missing_node() -> None:
    graph = Graph[int](entrypoint="missing")

    with pytest.raises(GraphError, match="missing node"):
        graph.run(1)


def test_graph_raises_when_step_limit_is_exceeded() -> None:
    graph = Graph[int](entrypoint="loop", max_steps=2)
    graph.add_node("loop", lambda state: state + 1)
    graph.add_edge("loop", "loop")

    with pytest.raises(GraphError, match="max_steps=2"):
        graph.run(0)
