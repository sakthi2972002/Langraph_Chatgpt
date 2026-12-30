from langchain_core.messages import HumanMessage

from backend.graph.workflow import create_chatbot

chatbot = create_chatbot()

response = chatbot.invoke({
    "messages" : [
        HumanMessage(content="what is python?")
    ]
})

print(response["messages"][-1].content)