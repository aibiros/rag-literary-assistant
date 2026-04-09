def build_retriever(vectorstore):
    return vectorstore.as_retriever(search_kwargs={"k": 4})
