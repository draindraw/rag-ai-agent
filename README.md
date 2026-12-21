# RAG AI Agent — Intelligent PDF Question Answering

An end-to-end Retrieval-Augmented Generation (RAG) application that allows users to upload PDF documents and interact with them through natural language queries.

The system combines semantic search, vector embeddings, Large Language Models (LLMs), and event-driven workflows to generate context-aware responses grounded in document content.

## Features

- PDF document ingestion and text extraction.
- Document chunking and vector embedding generation.
- Semantic similarity search using Qdrant.
- Context-aware answer generation using OpenRouter API.
- Event-driven workflow orchestration using Inngest.
- Asynchronous document ingestion and query processing.
- Interactive user interface built with Streamlit.
- Modular and maintainable backend architecture.
- Structured workflow results using Pydantic.
- Docker-based vector database setup.

## System Architecture

![image alt](https://github.com/draindraw/rag-ai-agent/blob/6e5677d38ac3660bfbc7b45c39cee114b7d5f037/draindraw-rag-ai-agent-diagram.png)

The application is divided into four major layers:

- **User Interface:** Streamlit handles PDF uploads and user queries.
- **Workflow Orchestration:** Inngest manages document ingestion and question-answering workflows.
- **Retrieval Layer:** Handles document chunking, embedding generation, vector storage and semantic search.
- **Generation Layer:** OpenRouter API generates answers using retrieved document context.

## How It Works

### 1. Document Ingestion Pipeline

1. The user uploads a PDF through the Streamlit interface.
2. An ingestion event is sent to Inngest.
3. The PDF is loaded and divided into smaller text chunks.
4. Text chunks are converted into vector embeddings using OpenRouter API.
5. Embeddings and associated document content are stored in Qdrant.

### 2. Question Answering Pipeline

1. The user submits a natural language question.
2. Inngest triggers the question-answering workflow.
3. The question is converted into a vector embedding.
4. Qdrant retrieves semantically relevant document chunks.
5. Retrieved context and the question are passed to the LLM.
6. The generated response is displayed through Streamlit.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| FastAPI | Backend API |
| Streamlit | Interactive user interface |
| Inngest | Event-driven workflow orchestration |
| Qdrant | Vector database and semantic search |
| OpenRouter API | Text embeddings and LLM inference |
| Pydantic | Data validation and structured results |
| Docker | Vector database containerisation |
| RAG | Context-aware response generation |

## Project Structure

```text
rag-ai-agent/
│
├── main.py              # Backend and Inngest workflows
├── streamlit_app.py     # Streamlit user interface
├── data_loader.py       # PDF processing and embeddings
├── vector_db.py         # Qdrant storage and retrieval
├── custom_types.py      # Structured workflow results
├── requirements.txt     # Project dependencies
├── .env                 # Local environment variables
├── .gitignore
├── assets/
│   └── architecture.webp
└── README.md
```

## Installation and Setup

### Prerequisites

- Python
- Docker Desktop
- Node.js and npm
- OpenRouter API key
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/draindraw/rag-ai-agent.git
cd rag-ai-agent
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\activate
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
OPENROUTER_API_KEY=your_api_key_here
```

Obtain an API key from:

https://openrouter.ai/keys

Never commit your `.env` file or API credentials to GitHub.

### 5. Start Qdrant

Ensure Docker Desktop is running.

```bash
docker run -d --name qdrantRagDb -p 6333:6333 -v qdrant_storage:/qdrant/storage qdrant/qdrant
```

Qdrant Dashboard:

http://localhost:6333/dashboard

### 6. Start the FastAPI Backend

```bash
uvicorn main:app --reload
```

### 7. Start the Inngest Development Server

Open a separate terminal:

```bash
npx inngest-cli@latest dev
```

Inngest Dashboard:

http://localhost:8288

### 8. Launch the Streamlit Application

Open another terminal:

```bash
streamlit run streamlit_app.py
```

Application URL:

http://localhost:8501

## Use Cases

- Intelligent document assistants.
- Research paper analysis.
- Knowledge base question answering.
- Educational and study assistants.
- Enterprise document retrieval.
- Technical documentation analysis.

## Key Engineering Concepts

This project demonstrates practical implementation of:

- Retrieval-Augmented Generation (RAG).
- Large Language Model integration.
- Vector embeddings and semantic similarity search.
- Event-driven system architecture.
- Asynchronous workflow orchestration.
- Document ingestion and retrieval pipelines.
- Modular backend development.
- API integration and data validation.

## Future Enhancements

- Hybrid retrieval using BM25 and vector search.
- Cross-encoder reranking for improved retrieval relevance.
- RAG evaluation using RAGAS.
- Conversational memory and multi-turn interactions.
- Source citations and page-level references.
- Support for multiple document formats.
- Cloud deployment and monitoring.
- Response caching and latency optimisation.

## Author

**Debtanu Datta**

AI/ML and Generative AI Developer

GitHub: https://github.com/draindraw
