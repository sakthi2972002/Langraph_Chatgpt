from backend.rag.document_loader import load_pdf
from backend.rag.text_splitter import split_documents
from backend.rag.vector_store import create_vector_store
from backend.rag.retriever import get_retriever
from backend.rag.rag_chain import create_rag_chain


documents = load_pdf("Sakthivel_V_Resume.pdf")

chunks = split_documents(documents)

vector_store = create_vector_store(chunks)

retriever = get_retriever(vector_store)

rag_chain = create_rag_chain(retriever)

question = "the document is about?"

answer = rag_chain(question)

print("\nAnswer:")
print(answer)