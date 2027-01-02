from backend.services.llm import get_llm
from backend.graph.state import Chatstate
from backend.tools.calculator import calculator
from backend.tools.web_search import web_search
from backend.tools.document_qa import document_qa

tools = [calculator, web_search, document_qa]

llm = get_llm()

llm_with_tools = llm.bind_tools(tools)

def Chatbot_node(state: Chatstate):

    response = llm_with_tools.invoke(state["messages"])

    return{
        "messages" :[response] 
    }