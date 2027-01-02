from backend.rag.vector_store import load_vector_store
from backend.rag.retriever import get_retriever

# Load existing vector database
vector_store = load_vector_store()

print("Total stored documents:", vector_store._collection.count())

# Create retriever
retriever = get_retriever(vector_store)

# Ask a question
question = "Summarize my resume"

results = retriever.invoke(question)

for index, result in enumerate(results):
    print(f"\nResult {index + 1}:")
    print(result.page_content)