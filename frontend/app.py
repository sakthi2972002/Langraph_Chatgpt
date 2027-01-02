import os
import streamlit as st
import requests
import codecs

# FastAPI backend URL
BASE_URL = os.getenv(
    "BACKEND_URL",
    "http://127.0.0.1:8000"
)


# Fetch all conversations
def get_all_threads():
    try:
        response = requests.get(
            f"{BASE_URL}/threads",
            timeout=10
        )
        response.raise_for_status()
        return response.json().get("threads", [])

    except requests.RequestException as e:
        st.error(f"Unable to fetch conversations: {e}")
        return []


# Fetch uploaded documents
def get_all_documents():
    try:
        response = requests.get(
            f"{BASE_URL}/documents",
            timeout=10
        )
        response.raise_for_status()
        return response.json().get("documents", [])

    except requests.RequestException as e:
        st.error(f"Unable to fetch documents: {e}")
        return []


# Fetch selected conversation history
def get_thread_history(thread_id):
    try:
        response = requests.get(
            f"{BASE_URL}/threads/{thread_id}",
            timeout=10
        )
        response.raise_for_status()
        return response.json().get("history", [])

    except requests.RequestException as e:
        st.error(f"Unable to fetch chat history: {e}")
        return []


# Create a new conversation
def create_new_thread():
    try:
        response = requests.post(
            f"{BASE_URL}/threads",
            timeout=30
        )
        response.raise_for_status()

        data = response.json()

        st.session_state.thread_id = data["thread_id"]
        st.session_state.chat_history = []

        st.rerun()

    except requests.RequestException as e:
        st.error(f"Unable to create conversation: {e}")


# Delete a conversation
def delete_thread(thread_id):
    try:
        response = requests.delete(
            f"{BASE_URL}/threads/{thread_id}",
            timeout=10
        )
        response.raise_for_status()

        if st.session_state.thread_id == thread_id:
            st.session_state.thread_id = None
            st.session_state.chat_history = []

        st.rerun()

    except requests.RequestException as e:
        st.error(f"Unable to delete conversation: {e}")


# Delete uploaded document
def delete_document(document_id):
    try:
        response = requests.delete(
            f"{BASE_URL}/documents/{document_id}",
            timeout=30
        )
        response.raise_for_status()

        st.success("Document deleted successfully!")

        st.rerun()

    except requests.RequestException as e:
        st.error(f"Unable to delete document: {e}")


# Page configuration
st.set_page_config(
    page_title="LangGraph ChatGPT",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 LangGraph ChatGPT")


# Initialize session state
if "thread_id" not in st.session_state:
    st.session_state.thread_id = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "selected_document_ids" not in st.session_state:
    st.session_state.selected_document_ids = []


# Sidebar
with st.sidebar:

    st.title("💬 Conversations")

    # New Chat
    if st.button(
        "➕ New Chat",
        use_container_width=True
    ):
        create_new_thread()

    st.divider()

    # PDF Upload
    st.subheader("📄 Upload Documents")

    uploaded_file = st.file_uploader(
        "Upload a PDF",
        type=["pdf"]
    )

    if uploaded_file is not None:

        if st.button(
            "Upload PDF",
            use_container_width=True
        ):

            try:

                with st.spinner("Processing PDF..."):

                    response = requests.post(
                        f"{BASE_URL}/upload-pdf",
                        files={
                            "file": (
                                uploaded_file.name,
                                uploaded_file.getvalue(),
                                "application/pdf"
                            )
                        },
                        timeout=(10, 300)
                    )

                    response.raise_for_status()

                    data = response.json()

                    st.success(data["message"])

                    st.write(
                        f"Pages processed: {data['total_pages']}"
                    )

                    st.write(
                        f"Chunks created: {data['total_chunks']}"
                    )

                st.rerun()

            except requests.RequestException as e:

                st.error(f"PDF upload failed: {e}")

    st.divider()

    # Uploaded documents list
    st.subheader("📚 Uploaded Documents")

    documents = get_all_documents()

    if documents:

        for document in documents:

            col1, col2 = st.columns([4, 1])

            with col1:

                st.write(
                    f"📄 {document['filename']}"
                )

                st.caption(
                    f"Pages: {document['total_pages']} | "
                    f"Chunks: {document['total_chunks']}"
                )

            with col2:

                if st.button(
                    "🗑️",
                    key=f"delete_document_{document['document_id']}"
                ):

                    delete_document(
                        document["document_id"]
                    )

    else:

        st.info("No documents uploaded yet.")

    st.divider()

    # Select PDFs for RAG
    st.subheader("🔍 Select PDFs for AI Chat")

    # Create document ID and filename mapping
    document_options = {
        document["document_id"]: document["filename"]
        for document in documents
    }

    # Remove deleted document IDs from previous selection
    valid_document_ids = list(document_options.keys())

    st.session_state.selected_document_ids = [
        document_id
        for document_id in st.session_state.selected_document_ids
        if document_id in valid_document_ids
    ]

    # Multi-document selection
    selected_document_ids = st.multiselect(
        "Choose documents to search",
        options=valid_document_ids,
        format_func=lambda document_id: document_options[document_id],
        key="selected_document_ids"
    )

    if selected_document_ids:
        st.caption(
            f"{len(selected_document_ids)} document(s) selected."
        )
    else:
        st.caption("No documents selected.")

    st.divider()

    # Conversation list
    st.subheader("Your conversations")

    threads = get_all_threads()

    for thread in threads:

        thread_id = thread["thread_id"]
        title = thread.get("title") or "New Chat"

        col1, col2 = st.columns([4, 1])

        with col1:

            if st.button(
                title,
                key=f"chat_{thread_id}",
                use_container_width=True
            ):

                st.session_state.thread_id = thread_id

                st.session_state.chat_history = get_thread_history(
                    thread_id
                )

                st.rerun()

        with col2:

            if st.button(
                "🗑️",
                key=f"delete_{thread_id}"
            ):

                delete_thread(thread_id)


# Display conversation history
for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):
        st.write(message["content"])


# Chat input
user_input = st.chat_input(
    "Message LangGraph ChatGPT..."
)


if user_input:

    if not st.session_state.thread_id:

        st.warning("Please create a new chat first.")

    else:

        with st.chat_message("user"):
            st.write(user_input)

        try:

            response = requests.post(
                f"{BASE_URL}/chat",
                json={
                    "thread_id": st.session_state.thread_id,
                    "message": user_input,
                    "document_ids": selected_document_ids
                },
                stream=True,
                timeout=(10, 300)
            )

            if response.status_code == 200:

                with st.chat_message("assistant"):

                    with st.spinner("Thinking..."):

                        def response_generator():

                            decoder = codecs.getincrementaldecoder(
                                "utf-8"
                            )()

                            for chunk in response.iter_content(
                                chunk_size=1024
                            ):

                                if not chunk:
                                    continue

                                text = decoder.decode(chunk)

                                if text:
                                    yield text

                            remaining = decoder.decode(
                                b"",
                                final=True
                            )

                            if remaining:
                                yield remaining

                        st.write_stream(response_generator())

                response.close()

                st.session_state.chat_history = get_thread_history(
                    st.session_state.thread_id
                )

                st.rerun()

            else:

                st.error(
                    f"Backend error {response.status_code}: "
                    f"{response.text}"
                )

                response.close()

        except requests.Timeout:

            st.error(
                "The AI response is taking too long. Please try again."
            )

        except requests.ConnectionError:

            st.error(
                "Cannot connect to FastAPI. Check whether "
                "the backend server is running."
            )

        except requests.RequestException as e:

            st.error(f"Chat request failed: {e}")
