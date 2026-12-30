import sqlite3

from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.sqlite import SqliteSaver

from backend.graph.state import Chatstate
from backend.graph.nodes import Chatbot_node, tools


def create_chatbot():

    graph = StateGraph(Chatstate)

    # Add nodes
    graph.add_node("Chatbot", Chatbot_node)
    graph.add_node("tools", ToolNode(tools))

    # Add edges
    graph.add_edge(START, "Chatbot")

    # Conditional routing
    graph.add_conditional_edges(
        "Chatbot",
        tools_condition,
        {
            "tools": "tools",
            "__end__": END
        }
    )

    graph.add_edge("tools", "Chatbot")

    # SQLite checkpointing
    conn = sqlite3.connect(
        database="chatbot.db",
        check_same_thread=False
    )

    checkpointer = SqliteSaver(conn)

    chatbot = graph.compile(checkpointer=checkpointer)

    return chatbot