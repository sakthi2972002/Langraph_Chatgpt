from backend.graph.workflow import create_chatbot
from langchain_core.messages import HumanMessage

chatbot = create_chatbot()


def test_general_question():

    response = chatbot.invoke(
        {
            "messages": [
                HumanMessage(content="What is Python?")
            ]
        },
        config={
            "configurable": {
                "thread_id": "test_general"
            }
        }
    )

    assert len(response["messages"]) > 0


def test_calculator():

    response = chatbot.invoke(
        {
            "messages": [
                HumanMessage(content="Calculate 250 * 40")
            ]
        },
        config={
            "configurable": {
                "thread_id": "test_calculator"
            }
        }
    )

    answer = response["messages"][-1].content

    assert "10,000" in str(answer) or "10000" in str(answer)


def test_document_qa():

    response = chatbot.invoke(
        {
            "messages": [
                HumanMessage(
                    content="What technical skills are mentioned in my resume?"
                )
            ]
        },
        config={
            "configurable": {
                "thread_id": "test_document_qa"
            }
        }
    )

    assert len(response["messages"][-1].content) > 0