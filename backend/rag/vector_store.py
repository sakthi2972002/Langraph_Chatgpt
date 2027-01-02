
from langchain_chroma import Chroma

from backend.rag.embeddings import get_embeddings


# Create vector store and save document chunks
def create_vector_store(chunks):

    embeddings = get_embeddings()

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name="pdf_documents",
        persist_directory="./chroma_db"
    )

    return vector_store


# Load existing vector store
def load_vector_store():

    embeddings = get_embeddings()

    vector_store = Chroma(
        collection_name="pdf_documents",
        embedding_function=embeddings,
        persist_directory="./chroma_db"
    )

    return vector_store


# Delete a document using its document ID
def delete_document_from_vector_store(document_id: str):
    vector_store = load_vector_store()

    vector_store.delete(
        where={"document_id": document_id}
    )

    return True
