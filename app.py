import streamlit as st
import requests

# App Configuration
st.set_page_config(page_title="RAG Chatbot Workspace", layout="wide")
st.title("📚 Intelligent RAG Chatbot")
st.subheader("Upload documents and extract immediate technical insights.")

BACKEND_URL = "http://127.0.0.1:5000"

# Initialize Session State for Conversation History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar for Document Management
with st.sidebar:
    st.header("Document Ingestion")
    uploaded_files = st.file_uploader(
        "Upload PDF or TXT Documents or DOCX Files", 
        type=["pdf", "txt", "docx"], 
        accept_multiple_files=True
    )
    
    if st.button("Process & Index Documents"):
        if uploaded_files:
            for uploaded_file in uploaded_files:
                with st.spinner(f"Processing {uploaded_file.name}..."):
                    # Format file payload to send to Flask
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    try:
                        response = requests.post(f"{BACKEND_URL}/upload", files=files)
                        if response.status_code == 200:
                            st.success(f"Indexed: {uploaded_file.name}")
                        else:
                            st.error(f"Error processing {uploaded_file.name}: {response.json().get('error')}")
                    except Exception as e:
                        st.error(f"Cannot connect to backend server: {str(e)}")
        else:
            st.warning("Please upload at least one document first.")

# Main Chat Workspace Interface
# Display existing conversation history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept Natural Language User Queries
if user_query := st.chat_input("Ask a question about your uploaded documentation:"):
    # Append user question to UI
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.markdown(user_query)
        
    # Query Backend API
    with st.chat_message("assistant"):
        with st.spinner("Analyzing context and generating response..."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/query", 
                    json={"question": user_query}
                )
                
                if response.status_code == 200:
                    res_data = response.json()
                    answer = res_data.get("answer")
                    sources = res_data.get("sources", [])
                    
                    # Formatting response with source markdown references
                    clean_sources = [s.split('/')[-1] for s in sources] # Show just the filename
                    full_response = f"{answer}\n\n**Sources:** " + ", ".join([f"`{s}`" for s in clean_sources])
                    st.markdown(full_response)
                    
                    # Store response in session state
                    st.session_state.messages.append({"role": "assistant", "content": full_response})
                else:
                    error_msg = f"Backend Error: {response.json().get('error')}"
                    st.error(error_msg)
            except Exception as e:
                st.error(f"Could not connect to backend server: {str(e)}")