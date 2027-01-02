from langchain_core.tools import tool
from langgraph.prebuilt import ToolRuntime

from backend.rag.vector_store import load_vector_store
from backend.rag.retriever import get_retriever
from backend.rag.rag_chain import create_rag_chain


@tool
def document_qa(
    question: str,
    runtime: ToolRuntime
) -> str:
    """
    Answer questions using the selected uploaded PDF documents.
    """

    document_ids = runtime.context.get("document_ids", [])

    if not document_ids:
        return "No PDF documents have been selected."

    vector_store = load_vector_store()

    retriever = get_retriever(
        vector_store,
        document_ids=document_ids
    )

    rag_chain = create_rag_chain(retriever)

    answer = rag_chain(question)

    return answer