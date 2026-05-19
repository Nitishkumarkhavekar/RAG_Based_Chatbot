import os
import sys
import traceback
from flask import Flask, request, jsonify
from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_ollama import OllamaEmbeddings, OllamaLLM
from langchain_chroma import Chroma

# ==========================================
# STEP 1: INITIALIZATION & GLOBAL CONFIG
# ==========================================
app = Flask(__name__)

UPLOAD_FOLDER = "uploaded_docs"
CHROMA_DIR = "chroma_db"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

embeddings = OllamaEmbeddings(model="nomic-embed-text")
vector_store = Chroma(persist_directory=CHROMA_DIR, embedding_function=embeddings)

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

# ==========================================
# STEP 2: MULTI-FORMAT DOCUMENT PROCESSING
# ==========================================
def process_file(file_path):
    """Dynamically loads PDF, TXT, or DOCX files and cuts them into chunks."""
    if file_path.endswith('.pdf'):
        loader = PyPDFLoader(file_path)
    elif file_path.endswith('.txt'):
        loader = TextLoader(file_path)
    elif file_path.endswith('.docx') or file_path.endswith('.doc'):
        loader = Docx2txtLoader(file_path)
    else:
        return []
    
    documents = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = text_splitter.split_documents(documents)
    return chunks

@app.route("/upload", methods=["POST"])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    if file:
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(file_path)
        
        try:
            chunks = process_file(file_path)
            if chunks:
                vector_store.add_documents(chunks)
                return jsonify({"message": f"Successfully indexed {file.filename}", "chunks": len(chunks)}), 200
            else:
                return jsonify({"error": "Unsupported file format. Use PDF, TXT, or DOCX."}), 400
        except Exception as e:
            print("--- UPLOAD ERROR ---")
            traceback.print_exc()
            return jsonify({"error": str(e)}), 500


# ==========================================
# STEP 3: REFINED RETRIEVAL & QUERY PIPELINE
# ==========================================
@app.route("/query", methods=["POST"])
def query_bot():
    data = request.json
    user_question = data.get("question")
    
    if not user_question:
        return jsonify({"error": "Question is required"}), 400
    
    try:
        # REFINED PROMPT: Instructs the LLM that the data has already been extracted for it
        template = """You are an advanced, direct document analysis assistant. 
        The user has uploaded files, and their text contents have been extracted and provided below as context.
        Analyze the context thoroughly to answer the question. If the answer cannot be found in the context, 
        state clearly that it is not mentioned in the documents. Do not claim you cannot read files.
        
        Context:
        {context}
        
        Question: {question}
        
        Answer:"""
        
        prompt = ChatPromptTemplate.from_template(template)
        retriever = vector_store.as_retriever(search_kwargs={"k": 4}) # Pulls top 4 most relevant chunks
        
        llm = OllamaLLM(model="llama3.2")
        
        # Fetch relevant chunks
        retrieved_docs = retriever.invoke(user_question)
        sources = [doc.metadata.get("source", "Unknown") for doc in retrieved_docs]
        
        # Build chain
        rag_chain = (
            {"context": lambda x: format_docs(retrieved_docs), "question": RunnablePassthrough()}
            | prompt
            | llm
            | StrOutputParser()
        )
        
        answer = rag_chain.invoke(user_question)
        
        return jsonify({
            "answer": answer,
            "sources": list(set(sources))
        }), 200

    except Exception as e:
        print("--- QUERY ERROR ---")
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(port=5000, debug=True, use_reloader=False)