from backend.rag.document_loader import load_pdf
from backend.rag.text_splitter import split_documents
from backend.rag.vector_store import create_vector_store
from backend.rag.retriever import get_retriever

# Load PDF
documents = load_pdf("Sakthivel_V_Resume.pdf")

# Split PDF into chunks
chunks = split_documents(documents)

# Create vector database
vector_store = create_vector_store(chunks)

# Create retriever
retriever = get_retriever(vector_store)

# Ask a question
question = "What is this document about?"

# Retrieve relevant chunks
results = retriever.invoke(question)

for index, result in enumerate(results):
    print(f"\nResult {index + 1}")
    print(result.page_content)
    print("Metadata:", result.metadata)