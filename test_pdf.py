from backend.rag.document_loader import load_pdf

file_path = "Sakthivel_V_Resume.pdf"
documents = load_pdf(file_path)

print("Total pages:", len(documents))

for document in documents:
    print("\nPage:", document.metadata.get("page"))
    print(document.page_content[:500])