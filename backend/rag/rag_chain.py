
import os

from backend.services.llm import get_llm


def create_rag_chain(retriever):

    llm = get_llm()

    def rag_answer(question):

        # Retrieve relevant documents
        documents = retriever.invoke(question)
        if not documents:
            return "I couldn't find relevant information in the selected PDF documents."

        # Prepare context with source information
        context_parts = []

        sources = []

        for document in documents:

            # Get original uploaded filename
            source = document.metadata.get(
                "filename",
                os.path.basename(
                    document.metadata.get("source", "Unknown")
                )
            )

            # PyPDFLoader page numbers start from 0
            page = document.metadata.get("page")

            if page is not None:
                page_number = page + 1
            else:
                page_number = "Unknown"

            # Add source and content to context
            context_parts.append(
                f"""
                Source: {source}
                Page: {page_number}
                Content: {document.page_content}
                """
            )

            # Collect unique sources
            source_info = f"{source} - Page {page_number}"

            if source_info not in sources:
                sources.append(source_info)

        context = "\n\n".join(context_parts)

        # Create prompt
        prompt = f"""
        Answer the question using only the following context.

        Context:
        {context}

        Question:
        {question}

        Instructions:
        - Do not use information outside the context.
        - If the answer is unavailable, say you don't know.
        """

        # Generate answer
        response = llm.invoke(prompt)

        # Add source citations
        answer = response.content

        if sources:
            answer += "\n\nSources:\n"
            answer += "\n".join(
                f"- {source}" for source in sources
            )

        return answer

    return rag_answer
