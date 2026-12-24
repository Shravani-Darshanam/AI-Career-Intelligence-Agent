
from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, AnyMessage, HumanMessage
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages


class MemoryState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


def assistant_node(state: MemoryState):
    latest_message = state["messages"][-1]
    return {
        "messages": [
            AIMessage(content=f"Echo: {latest_message.content}")
        ]
    }


def build_test_graph(checkpointer):
    builder = StateGraph(MemoryState)
    builder.add_node("assistant", assistant_node)
    builder.add_edge(START, "assistant")
    builder.add_edge("assistant", END)
    return builder.compile(checkpointer=checkpointer)


def invoke_message(graph, thread_id, message):
    config = {"configurable": {"thread_id": thread_id}}

    graph.invoke(
        {"messages": [HumanMessage(content=message)]},
        config=config,
    )

    return config


def test_messages_persist_after_reopening_database(tmp_path):
    db_path = str(tmp_path / "memory.sqlite")
    thread_id = "persistent-thread"
    config = {"configurable": {"thread_id": thread_id}}

    with SqliteSaver.from_conn_string(db_path) as checkpointer:
        graph = build_test_graph(checkpointer)
        invoke_message(graph, thread_id, "Hello")

    with SqliteSaver.from_conn_string(db_path) as checkpointer:
        graph = build_test_graph(checkpointer)
        snapshot = graph.get_state(config)

        messages = snapshot.values["messages"]

        assert len(messages) == 2
        assert messages[0].content == "Hello"
        assert messages[1].content == "Echo: Hello"


def test_separate_threads_have_isolated_messages(tmp_path):
    db_path = str(tmp_path / "memory.sqlite")

    with SqliteSaver.from_conn_string(db_path) as checkpointer:
        graph = build_test_graph(checkpointer)

        config_a = invoke_message(graph, "thread-a", "Message A")
        config_b = invoke_message(graph, "thread-b", "Message B")

        messages_a = graph.get_state(config_a).values["messages"]
        messages_b = graph.get_state(config_b).values["messages"]

        assert messages_a[0].content == "Message A"
        assert messages_b[0].content == "Message B"

        assert all(
            message.content != "Message B" for message in messages_a
        )
        assert all(
            message.content != "Message A" for message in messages_b
        )


def test_delete_thread_removes_only_that_threads_memory(tmp_path):
    db_path = str(tmp_path / "memory.sqlite")

    with SqliteSaver.from_conn_string(db_path) as checkpointer:
        graph = build_test_graph(checkpointer)

        config_a = invoke_message(graph, "thread-a", "Message A")
        config_b = invoke_message(graph, "thread-b", "Message B")

        checkpointer.delete_thread("thread-a")

        deleted_snapshot = graph.get_state(config_a)
        remaining_snapshot = graph.get_state(config_b)

        assert not deleted_snapshot.values
        assert remaining_snapshot.values["messages"][0].content == "Message B"
