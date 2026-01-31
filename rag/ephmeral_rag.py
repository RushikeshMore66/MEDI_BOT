from langchain.schema import Document
from langchain_community.vectorstores import FAISS

def build_ephemeral_context(text_blocks, embeddings):
    docs = [Document(page_content=t) for t in text_blocks]
    vectorstore = FAISS.from_documents(docs, embeddings)

    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
    return retriever