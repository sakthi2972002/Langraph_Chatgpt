from backend.services.llm import get_llm
from backend.graph.state import Chatstate
from backend.tools.calculator import calculator

tools = [calculator]

llm = get_llm()

llm_with_tools = llm.bind_tools(tools)

def Chatbot_node(state: Chatstate):

    response = llm_with_tools.invoke(state["messages"])

    return{
        "messages" :[response] 
    }