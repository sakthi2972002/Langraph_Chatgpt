def get_retriever(vector_store, document_ids=None):

    search_kwargs = {
        "k": 10
    }

    if document_ids:
        search_kwargs["filter"] = {
            "document_id": {
                "$in": document_ids
            }
        }

    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs=search_kwargs
    )

    return retriever