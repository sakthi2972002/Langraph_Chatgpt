from fastapi import APIRouter
from uuid import uuid4
from backend.graph.workflow import create_chatbot
from langchain_core.messages import HumanMessage
from pydantic import BaseModel
from backend.graph.workflow import get_all_threads
from backend.graph.workflow import delete_thread
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from backend.graph.workflow import save_thread_metadata
from backend.services.llm import get_llm
from backend.graph.workflow import update_thread_title
from backend.graph.workflow import update_thread_timestamp
from fastapi.responses import StreamingResponse
from backend.rag.vector_store import delete_document_from_vector_store

router = APIRouter()
chatbot = create_chatbot()

class ChatRequest(BaseModel):
    thread_id: str = Field(min_length=1, description="Unique conversation ID")
    message: str = Field(min_length=1, description="User message")
    document_ids: list[str] = Field(default_factory=list)

def generate_title(message: str):

    llm = get_llm()

    prompt = f"""
    Generate a short conversation title based on this message.

    Rules:
    - Maximum 6 words.
    - Do not use quotation marks.
    - Return only the title.

    User message: {message}
    """

    response = llm.invoke(prompt)

    return response.content.strip()

@router.post("/threads")
def create_thread():

    thread_id = str(uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    # Initialize an empty LangGraph checkpoint
    chatbot.update_state(
        config,
        {"messages": []}
    )
    save_thread_metadata(thread_id)
    return {
        "thread_id": thread_id,
        "message": "New conversation created successfully"
    }

    


@router.post("/chat")
def chat(request: ChatRequest):

    config = {
        "configurable": {
            "thread_id": request.thread_id
        }
    }

    state = chatbot.get_state(config)

    if not state.values:
        raise HTTPException(
            status_code=404,
            detail="Thread not found."
        )

    is_first_message = len(
        state.values.get("messages", [])
    ) == 0

    def generate_response():

        for message_chunk, metadata in chatbot.stream(
        {"messages": [HumanMessage(content=request.message)]},
        config=config,
        context={
            "document_ids": request.document_ids
            },
        stream_mode="messages"
        ):

            # Only display the chatbot node's text output
            if metadata.get("langgraph_node") != "Chatbot":
                continue

            content = message_chunk.content

            if isinstance(content, str):
                if content:
                    yield content

            elif isinstance(content, list):
                for block in content:
                    if isinstance(block, dict) and block.get("type") in [
                        "text", "output_text"
                    ]:
                        yield block.get("text", "")

        # Update conversation metadata after generation
        update_thread_timestamp(request.thread_id)

        if is_first_message:
            title = generate_title(request.message)
            update_thread_title(request.thread_id, title)

    return StreamingResponse(
        generate_response(),
        media_type="text/plain"
    )
@router.get("/threads/{thread_id}")
def get_thread_history(thread_id: str):

    state = chatbot.get_state(
        config={
            "configurable": {
                "thread_id": thread_id
            }
        }
    )

    messages = state.values.get("messages", [])

    history = []

    for message in messages:

        content = message.content

        # Extract readable text from structured content
        if isinstance(content, list):

            text_parts = []

            for block in content:

                if isinstance(block, str):
                    text_parts.append(block)

                elif isinstance(block, dict):

                    if block.get("type") in ["text", "output_text"]:
                        text_parts.append(block.get("text", ""))

            content = "\n".join(text_parts)

        history.append({
            "role": "user" if message.type == "human" else "assistant",
            "content": content
        })

    return {
        "thread_id": thread_id,
        "history": history
    }

@router.get("/threads")
def list_threads():
    threads = get_all_threads()
    return {"threads": threads}

@router.delete("/threads/{thread_id}")
def remove_thread(thread_id: str):
    delete_thread(thread_id)

    return {
        "thread_id": thread_id,
        "message": "Conversation deleted successfully"
    }