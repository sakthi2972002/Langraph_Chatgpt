from backend.services.llm import get_llm


def create_rag_chain(retriever):

    llm = get_llm()

    def rag_answer(question):

        # Retrieve relevant documents
        documents = retriever.invoke(question)

        # Combine retrieved content
        context = "\n\n".join(
            document.page_content for document in documents
        )

        # Create prompt
        prompt = f"""
        Answer the question using only the following context.

        Context:
        {context}

        Question:
        {question}

        If the answer is not available in the context,
        say that you don't know.
        """

        # Generate answer
        response = llm.invoke(prompt)

        return response.content

    return rag_answer