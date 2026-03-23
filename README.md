# 📚 Enterprise Knowledge Management (EKM)

A modular, scalable **Enterprise Knowledge Management (EKM)** system powered by **Google Gemini AI**, designed to ingest, process, and query enterprise documents using **Retrieval-Augmented Generation (RAG)**.

---

## 🚀 Overview

This project demonstrates how to build an enterprise-grade knowledge system that can:

- 📄 Ingest multiple document formats (PDF, DOCX, PPTX, TXT)
- 🧠 Generate embeddings using Gemini models
- 🔍 Perform semantic search using FAISS
- 💬 Answer queries using Retrieval-Augmented Generation (RAG)

The system is built using a **modular architecture** with **singleton services** to ensure consistency, scalability, and maintainability.

---

## 🏗️ Architecture

### 🔹 Core Services

| Service | Description |
|--------|------------|
| **DocStoreService** | Handles document ingestion, parsing, chunking, and embedding generation |
| **VectorStoreServices** | Manages vector storage and similarity search using FAISS |
| **QueryService** | Executes RAG-based queries using retrieved document context |
| **SequenceGenerator** | Generates unique IDs for embeddings |

---

## 🔄 System Flow

```text
        Document Upload
               │
               ▼
     ┌────────────────────┐
     │  DocStoreService   │
     │ Parse + Chunk + Embed
     └────────────────────┘
               │
               ▼
     ┌────────────────────┐
     │ VectorStoreService │
     │  FAISS Index Store │
     └────────────────────┘
               │
               ▼
         User Query
               │
               ▼
     ┌────────────────────┐
     │   QueryService     │
     │ Retrieve + Generate│
     └────────────────────┘
               │
               ▼
          Final Answer
```
## ⚙️ Functional Requirements
### 📄 Document Processing (DocStoreService)
- Accepts PDF, DOCX, PPTX, TXT inputs
- Stores documents in a configurable directory
- Parses using:
    - PyPDF2 (PDF)
    - python-docx (DOCX)
    - python-pptx (PPTX)
- Chunks text with configurable size & overlap
- Generates embeddings using Gemini
- Implements Singleton pattern
### 🧠 Vector Storage (VectorStoreServices)
- Stores embeddings in FAISS index
- Maintains metadata (text, source document, etc.)
- Persists index and metadata to disk
- Performs cosine similarity search
- Singleton-based access
### 💬 Query & Generation (QueryService)
- Converts user queries into embeddings
- Retrieves relevant document chunks
- Uses Gemini LLM for RAG-based responses
- Configurable context size (top-k chunks)

### 🔧 Utility Services
- Unique sequence generation for embeddings
- Persistent sequence state management

## 🌳 Dependency Tree (Simplified)
```text
ekm-llm(v0.1.0)
├── google-genai
├── faiss-cpu
├── pandas
├── PyPDF2
├── python-docx
├── python-pptx
├── python-dotenv
└── scikit-learn
```
## 🛠️ Setup & Installation
```bash
git clone https://github.com/your-username/enterprise-knowledge-management.git
cd ekm-llm
uv venv .venv
.venv\Scripts\activate      # Windows
```
## 🔑 Environment Configuration
Create a .env file outside of github project (do not commit this file):
```text
GEMINI_API_KEY=your_api_key_here
BASE_DOC_PATH=c:/temp/documents
VECTOR_INDEX_PATH=./vector_store
```
## ▶️ Usage
Ingest Documents
python ingest.py
Query System
python query.py

## ⚠️ Assumptions
- Valid Gemini API access
- Stable internet connection
- Supported and non-corrupt documents
- Adequate storage for documents and indexes
## 🔮 Future Enhancements
- 📷 Image & audio document support
- 📦 Batch document processing
- ☁️ Cloud storage integration
- 🧠 Advanced RAG (re-ranking, multi-hop retrieval)
- 🌐 Web UI for interaction
- ⚡ Caching for performance optimization

##📬 Contact
For enterprise implementations or technical guidance:

📧 Email: brij_joe@yahoo.com

## ⭐ Support
If you find this project useful, please give it a ⭐ on GitHub!