from backend.rag.document_loader import load_pdf
from backend.rag.text_splitter import split_documents

file_path = "Sakthivel_V_Resume.pdf"

documents = load_pdf(file_path)

chunks = split_documents(documents)

print("Total PDF pages:", len(documents))
print("Total chunks:", len(chunks))

for index, chunk in enumerate(chunks):
    print(f"\nChunk {index + 1}")
    print("Metadata:", chunk.metadata)
    print("Content:", chunk.page_content[:200])