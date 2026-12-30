
from backend.rag.embeddings import get_embeddings

embeddings = get_embeddings()

text = "AWS EC2 is a virtual server."

vector = embeddings.embed_query(text)

print("Vector type:", type(vector))
print("Vector length:", len(vector))
print("First 10 values:", vector[:10])
