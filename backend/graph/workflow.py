
import sqlite3

from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.sqlite import SqliteSaver

from backend.graph.state import Chatstate, Context
from backend.graph.nodes import Chatbot_node, tools


# Shared SQLite connection and checkpointer
conn = sqlite3.connect(
    database="chatbot.db",
    check_same_thread=False
)

# Create thread metadata table
conn.execute("""
    CREATE TABLE IF NOT EXISTS threads (
        thread_id TEXT PRIMARY KEY,
        title TEXT DEFAULT 'New Chat',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
""")

conn.commit()

checkpointer = SqliteSaver(conn)


def create_chatbot():

    graph = StateGraph(
    Chatstate,
    context_schema=Context
)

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

    chatbot = graph.compile(checkpointer=checkpointer)

    return chatbot


def get_all_threads():
    result = conn.execute(
        """
        SELECT thread_id, title, created_at, updated_at
        FROM threads
        ORDER BY updated_at DESC
        """
    ).fetchall()

    threads = []

    for row in result:
        threads.append({
            "thread_id": row[0],
            "title": row[1],
            "created_at": row[2],
            "updated_at": row[3]
        })

    return threads


def delete_thread(thread_id: str):
    # Delete LangGraph checkpoint data
    checkpointer.delete_thread(thread_id)

    # Delete conversation metadata
    conn.execute(
        "DELETE FROM threads WHERE thread_id = ?",
        (thread_id,)
    )

    conn.commit()

    return True

def save_thread_metadata(thread_id: str):

    conn.execute(
        """
        INSERT INTO threads (thread_id)
        VALUES (?)
        """,
        (thread_id,)
    )

    conn.commit()

def update_thread_title(thread_id: str, title: str):
    conn.execute(
        """
        UPDATE threads
        SET title = ?, updated_at = CURRENT_TIMESTAMP
        WHERE thread_id = ?
        """,
        (title, thread_id)
    )
    conn.commit()

def update_thread_timestamp(thread_id: str):
    conn.execute(
        """
        UPDATE threads
        SET updated_at = CURRENT_TIMESTAMP
        WHERE thread_id = ?
        """,
        (thread_id,)
    )
    conn.commit()