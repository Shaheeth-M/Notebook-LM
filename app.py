import streamlit as st
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Import your modules
from utils.document_loader import load_documents
from utils.vector_store import create_vector_store, load_vector_store
from utils.rag_pipeline import answer_query
from utils.web_search import web_search

# ======================
# PAGE CONFIG
# ======================
st.set_page_config(page_title="NotebookLM Clone", layout="wide")

st.title("📘 NotebookLM Clone")

# ======================
# SIDEBAR
# ======================
st.sidebar.header("📂 Upload Documents")

uploaded_files = st.sidebar.file_uploader(
    "Upload PDF, TXT, DOCX",
    type=["pdf", "txt", "docx"],
    accept_multiple_files=True
)

# Process Documents Button
if st.sidebar.button("📥 Process Documents"):
    if uploaded_files:
        with st.spinner("Processing documents..."):
            docs = load_documents(uploaded_files)
            create_vector_store(docs)
        st.sidebar.success("Documents processed successfully!")
    else:
        st.sidebar.warning("Please upload files first.")

# Web Search Toggle
use_web = st.sidebar.checkbox("🌐 Allow Web Search")

# ======================
# SESSION STATE (CHAT)
# ======================
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# ======================
# USER INPUT
# ======================
query = st.chat_input("Ask something about your documents...")

if query:
    # Save user message
    st.session_state.messages.append({"role": "user", "content": query})

    with st.chat_message("user"):
        st.write(query)

    # Load vector store
    vector_store = None
    try:
        vector_store = load_vector_store()
    except:
        vector_store = None

    # ======================
    # ASSISTANT RESPONSE
    # ======================
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):

            result = answer_query(query, vector_store)

            # ======================
            # CASE 1: DOCUMENT ANSWER
            # ======================
            if result and result.get("answer"):
                st.write(result["answer"])

                # Show Sources
                st.markdown("### 📄 Sources")

                seen = set()

                for doc, score in result.get("sources", []):
                    snippet = doc.page_content[:300].strip()

                    # Clean filename from metadata
                    source_name = doc.metadata.get("source", "Unknown File")

                    # Remove duplicates
                    key = (source_name, snippet)

                    if snippet and key not in seen:
                        st.write(f"📄 **{source_name}** (score: {score:.2f})")
                        st.info(snippet)
                        seen.add(key)

            # ======================
            # CASE 2: WEB SEARCH
            # ======================
            elif use_web:
                st.write("🌐 Searching web...")

                try:
                    web_result = web_search(query)
                    st.write(web_result)
                except Exception as e:
                    st.error(f"Web search failed: {e}")

            # ======================
            # CASE 3: NO DATA
            # ======================
            else:
                st.warning("No relevant information found in documents.")

    # Save assistant message
    st.session_state.messages.append({
        "role": "assistant",
        "content": result["answer"] if result and result.get("answer") else "No answer found"
    })