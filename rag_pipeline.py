from langchain_community.chat_models import ChatOllama

def answer_query(query, vector_store):
    if vector_store is None:
        return {"answer": None, "sources": []}

    docs = vector_store.similarity_search_with_score(query, k=5)

    if not docs:
        return {"answer": None, "sources": []}

    context = "\n\n".join([doc.page_content for doc, _ in docs])

    llm = ChatOllama(model="llama3")

    prompt = f"""
Answer ONLY from the context below.

Context:
{context}

Question:
{query}
"""

    response = llm.invoke(prompt)

    return {
        "answer": response.content,
        "sources": docs
    }