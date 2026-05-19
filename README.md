# 📚  RAG Based Chatbot 


🚀 An enterprise-grade, completely locally hosted **Retrieval-Augmented Generation (RAG)** system designed for secure document intelligence. This workspace allows users to upload unstructured document formats concurrently (**PDF, DOCX, TXT**) and extract immediate, contextually grounded insights without any third-party API exposure or data leakage.

The system features a decoupled, microservice-inspired architecture pairing a high-throughput **Flask API backend** with an interactive **Streamlit frontend interface**—orchestrated seamlessly via **LangChain (LCEL)**, and accelerated by a local **ChromaDB** vector store and native **Ollama LLMs**.

---

## 🖼️ User Interface Preview

Below is the design layout of the interactive Streamlit user workspace and real-time conversational panel:

![RAG Chatbot Preview](Preview.png)

---

## 🛠️ Tech Stack & Key Toolkits

The system is engineered using a collection of lightweight, open-source, and version-locked libraries to guarantee local computation speed and reproducibility:

### 🎨 Frontend Layer
* **Streamlit (`v1.57.0`)**: Renders the complete web workspace layout, manages browser session state for chat message history, handles drag-and-drop client file payloads, and presents reactive loading indicators.

### ⚙️ Backend Layer
* **Flask (`v3.1.3`)**: Runs a robust Python WSGI microservice server hosting isolated API route endpoints (`/upload` and `/query`) to capture frontend payloads and route JSON streams.

### 🧬 Semantic & Orchestration Layer
* **LangChain Core (`v1.3.x`)**: Orchestrates the internal Retrieval-Augmented Generation workflow using LangChain Expression Language (LCEL) pipe (`|`) syntax.
* **LangChain Text Splitters**: Powers token chunking mechanisms via recursive character analysis algorithms.
* **LangChain Ollama / Chroma**: Connects third-party model bindings directly to native processing frameworks.

### 🗄️ Database & Vector Analytics
* **ChromaDB (`v1.5.x`)**: Serves as the embedded, high-performance vector database engine. It persists 768-dimensional document coordinate maps directly onto local storage drives for instant query similarity matching.

### 🧠 Local AI Engine Layer
* **Ollama (Llama 3.2)**: Executes an on-premise, 3-Billion parameter large language model optimized for rapid inference and tight context windows on standard system RAM.
* **Ollama (Nomic-Embed-Text)**: Computes local semantic vectors utilizing a high-performance text embedding model with an 8192-token context capacity.

### 📄 Document Parsers
* **PyPDF (`v6.11.0`)**: Extracts raw text blocks directly out of complex, multi-layered Portable Document Format files.
* **Docx2txt**: Handles data mining and strings extraction from unformatted Microsoft Word templates.

---

## ⚙️ Architecture & Data Workflows

To preserve runtime stability under high computing loads, the application completely separates the document data preparation lifecycle from the user's conversational query lifecycle.

### 🔄 Workflow 1: Document Ingestion Pipeline

This workflow captures unstructured files, breaks them down to prevent context-window crowding, transforms them into high-dimensional space, and writes them to the database index.

```text
  [📂 User Document Upload] 
             │
             ▼
  [⚙️ Flask API /upload] ──► (Routes payload based on extension: .pdf, .docx, .txt)
                                     │
                                     ▼
  [✂️ Recursive Character Splitter] ──► (Cuts text into 1,000-char chunks, 200-char overlap)
                                     │
                                     ▼
  [🧬 Ollama: nomic-embed-text] ──► (Computes 768-dimensional dense vector embeddings)
                                     │
                                     ▼
  [🗄️ Local ChromaDB Index] ──► (Permanently persists vector matrices onto disk storage)
