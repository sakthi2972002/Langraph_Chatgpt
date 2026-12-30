from backend.services.llm import get_llm

llm = get_llm()

response = llm.invoke("What is LangGraph?")

print(response.content)