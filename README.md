# 📚  RAG Based Chatbot 

🚀 An enterprise-ready, completely locally hosted **Retrieval-Augmented Generation (RAG)** chatbot system. This application empowers users to upload multiple document formats concurrently (**PDF, DOCX, TXT**) and extract secure, contextually accurate answers without sensitive data ever leaving the local machine. 

Built using a decoupled microservice architecture pairing a high-performance **Flask API backend** with an interactive **Streamlit frontend interface**, orchestrated via **LangChain**, and accelerated by **ChromaDB** and local **Ollama LLMs**.

---

## 🖼️ User Interface Preview

Below is a preview of the interactive Streamlit user workspace and conversational panel:

![RAG Chatbot Preview](Preview.png)
*(💡 Tip: Ensure your interface screenshot is saved as `job_market_dashboard.png` in your repository root directory so it renders perfectly on your GitHub profile page!)*

---

## ⚙️ Core Architecture & Data Workflow

The application separates intensive text extraction, tokenization, and vector similarity processing from frontend state rendering to guarantee optimal runtime stability:

```text
[📂 User Document Upload] ──> [⚙️ Flask Backend API] ──> [✂️ Recursive Text Splitter]
                                                                  │
                                                                  ▼
[🗄️ ChromaDB Vector Store] <── [🧬 Ollama Embeddings] <── [🧩 Text Chunks (1000 char)]
          │
          └─────────────(🔍 Semantic Similarity Search: Top 4 Chunks)─────────────┐
                                                                                  ▼
[💬 User Chat Query] ──> [🎨 Streamlit UI Workspace] ──> [🧠 Ollama LLM: Llama 3.2] ──> [🎯 Context Answer + Sources]
