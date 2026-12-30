from langchain_core.messages import HumanMessage
from backend.graph.workflow import create_chatbot

chatbot = create_chatbot()

config = {
    "configurable": {
        "thread_id": "user-001"
    }
}

# response = chatbot.invoke(
#     {
#         "messages": [
#             HumanMessage(
#                 content="Search the web for the latest Python 3.14 features."
#             )
#         ]
#     },
#     config=config
# )

# print(response["messages"][-1].content)

print(chatbot.get_graph().draw_mermaid())