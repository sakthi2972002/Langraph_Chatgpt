from backend.tools.document_qa import document_qa

question = "Summarize my resume"

response = document_qa.invoke({
    "question": question
})

print("\nRAG Tool Answer:")
print(response)