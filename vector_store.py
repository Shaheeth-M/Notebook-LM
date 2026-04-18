from langchain_chroma import Chroma
from utils.embeddings import get_embeddings

DB_DIR = "chroma_db"

def create_vector_store(documents):
    embeddings = get_embeddings()

    db = Chroma.from_documents(
        documents,
        embedding=embeddings,
        persist_directory=DB_DIR
    )

def load_vector_store():
    embeddings = get_embeddings()
    return Chroma(
        persist_directory=DB_DIR,
        embedding_function=embeddings
    )