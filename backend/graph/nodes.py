from backend.services.llm import get_llm
from backend.graph.state import Chatstate

llm = get_llm()

def Chatbot_node(state: Chatstate):

    response = llm.invoke(state["messages"])

    return{
        "messages" :[response] 
    }