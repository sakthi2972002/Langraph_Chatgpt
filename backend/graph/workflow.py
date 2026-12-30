from langgraph.graph import StateGraph , START, END

from backend.graph.state import Chatstate
from backend.graph.nodes import Chatbot_node

def create_chatbot():

    graph = StateGraph(Chatstate)

    #Nodes
    graph.add_node("Chatbot", Chatbot_node)

    #edges

    graph.add_edge(START, "Chatbot")
    graph.add_edge("Chatbot", END)

    Chatbot = graph.compile()

    return Chatbot

