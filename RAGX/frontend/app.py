"""
Streamlit frontend for RAGX application.
"""

import streamlit as st
import requests
import json
from typing import List
import uuid

# Configure page
st.set_page_config(
    page_title="RAGX - Enterprise RAG System",
    page_icon="🤖",
    layout="wide"
)

# API Configuration
API_BASE_URL = "http://localhost:8000/api"

# Initialize session state
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "uploaded_docs" not in st.session_state:
    st.session_state.uploaded_docs = []


# Sidebar
with st.sidebar:
    st.title("⚙️ Configuration")
    
    # Session ID display
    st.info(f"Session ID: `{st.session_state.session_id}`")
    
    # Document Upload
    st.header("📄 Upload Documents")
    uploaded_files = st.file_uploader(
        "Upload PDF documents",
        type="pdf",
        accept_multiple_files=True,
        key="file_uploader"
    )
    
    if uploaded_files:
        for uploaded_file in uploaded_files:
            if st.button(f"Upload: {uploaded_file.name}", key=f"upload_{uploaded_file.name}"):
                with st.spinner(f"Processing {uploaded_file.name}..."):
                    try:
                        files = {"file": uploaded_file}
                        response = requests.post(
                            f"{API_BASE_URL}/upload",
                            files=files,
                            timeout=120
                        )
                        
                        if response.status_code == 200:
                            result = response.json()
                            st.session_state.uploaded_docs.append(result)
                            st.success(
                                f"✅ Uploaded {uploaded_file.name}\n"
                                f"Pages: {result['pages']}\n"
                                f"Chunks: {result['chunks']}"
                            )
                        else:
                            st.error(f"Upload failed: {response.text}")
                    except Exception as e:
                        st.error(f"Error uploading file: {str(e)}")
    
    # Uploaded documents info
    if st.session_state.uploaded_docs:
        st.header("📚 Uploaded Documents")
        for doc in st.session_state.uploaded_docs:
            with st.expander(doc['file_name']):
                st.write(f"Document ID: `{doc['document_id']}`")
                st.write(f"Pages: {doc['pages']}")
                st.write(f"Chunks: {doc['chunks']}")
    
    # Collection info
    if st.button("📊 Show Collection Info"):
        try:
            response = requests.get(f"{API_BASE_URL}/collection-info")
            if response.status_code == 200:
                info = response.json()
                st.json(info)
        except Exception as e:
            st.error(f"Error fetching collection info: {str(e)}")
    
    # Settings
    st.header("🎛️ Settings")
    top_k = st.slider("Top K Results", min_value=1, max_value=20, value=5)
    use_reranking = st.checkbox("Use Reranking", value=True)
    
    # Clear session
    if st.button("🗑️ Clear Session"):
        st.session_state.messages = []
        st.session_state.session_id = str(uuid.uuid4())
        st.rerun()


# Main content
st.title("🤖 RAGX - Enterprise RAG System")
st.markdown("*Retrieval-Augmented Generation Knowledge Assistant*")

# Chat interface
st.subheader("💬 Chat")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # Display citations if available
        if message.get("citations"):
            with st.expander("📚 Sources"):
                for idx, citation in enumerate(message["citations"], 1):
                    st.write(f"[{idx}] {citation['file']} (Page {citation['page']})")


# Query input
if prompt := st.chat_input("Ask a question about your documents..."):
    # Add user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })
    
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Get response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        citations_placeholder = st.empty()
        
        try:
            # Prepare request
            query_request = {
                "session_id": st.session_state.session_id,
                "question": prompt,
                "top_k": top_k,
                "use_reranking": use_reranking
            }
            
            # Get response
            response = requests.post(
                f"{API_BASE_URL}/query",
                json=query_request,
                timeout=120
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Display answer
                message_placeholder.markdown(result["answer"])
                
                # Display citations
                if result["citations"]:
                    with citations_placeholder.expander("📚 Sources"):
                        for idx, citation in enumerate(result["citations"], 1):
                            st.write(f"[{idx}] {citation['file']} (Page {citation['page']})")
                
                # Store in history
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result["answer"],
                    "citations": result["citations"]
                })
                
                # Feedback section
                with st.expander("📝 Provide Feedback"):
                    col1, col2 = st.columns([1, 4])
                    
                    with col1:
                        rating = st.slider(
                            "Rate this response",
                            min_value=1,
                            max_value=5,
                            value=5,
                            key=f"rating_{len(st.session_state.messages)}"
                        )
                    
                    with col2:
                        feedback_text = st.text_input(
                            "Optional feedback",
                            key=f"feedback_{len(st.session_state.messages)}"
                        )
                    
                    if st.button("Submit Feedback", key=f"submit_{len(st.session_state.messages)}"):
                        try:
                            requests.post(
                                f"{API_BASE_URL}/feedback",
                                params={
                                    "session_id": st.session_state.session_id,
                                    "message_index": len(st.session_state.messages),
                                    "rating": rating,
                                    "feedback_text": feedback_text
                                }
                            )
                            st.success("Thank you for your feedback!")
                        except Exception as e:
                            st.error(f"Error submitting feedback: {str(e)}")
                
            else:
                st.error(f"Error: {response.text}")
        
        except Exception as e:
            st.error(f"Error processing query: {str(e)}")


# Footer
st.divider()
st.markdown(
    """
    <div style='text-align: center'>
        <p><strong>RAGX</strong> - Production-Grade Enterprise RAG System</p>
        <p>Built with ❤️ using LangChain, ChromaDB, and Ollama</p>
    </div>
    """,
    unsafe_allow_html=True
)
