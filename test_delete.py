from backend.rag.vector_store import load_vector_store

vector_store = load_vector_store()

results = vector_store.get(
    where={
        "document_id": "a98abea4-2db8-49e6-9fda-915dc30e0680"
    },
    include=["metadatas", "documents"]
)

print("Remaining chunks:", len(results["ids"]))
print("Remaining IDs:", results["ids"])