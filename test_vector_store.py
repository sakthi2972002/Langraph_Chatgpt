
from backend.rag.document_loader import load_pdf
from backend.rag.text_splitter import split_documents
from backend.rag.vector_store import create_vector_store

# Load PDF
documents = load_pdf("Sakthivel_V_Resume.pdf")

# Split into chunks
chunks = split_documents(documents)

# Store in ChromaDB
vector_store = create_vector_store(chunks)

print("Documents stored successfully!")

print("Total stored documents:", vector_store._collection.count())
