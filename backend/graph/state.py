from typing import Annotated, TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class Chatstate(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


class Context(TypedDict):
    document_ids: list[str]