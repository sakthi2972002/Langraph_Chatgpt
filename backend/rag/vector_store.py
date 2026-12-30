
from langchain_chroma import Chroma
from backend.rag.embeddings import get_embeddings


def create_vector_store(chunks):

    embeddings = get_embeddings()

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name="pdf_documents",
        persist_directory="./chroma_db"
    )

    return vector_store
