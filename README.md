# 🤖 AI Career Intelligence Agent

**An AI-powered career assistant for resume intelligence, job analysis, skill gap identification, and personalized career guidance.**

AI Career Intelligence Agent is a backend-focused AI application designed to help candidates understand their career profiles, evaluate job opportunities, identify missing skills, and make informed career development decisions.

Built using Python, FastAPI, Google Gemini, LangChain, and ChromaDB, the project combines backend engineering, Generative AI, and Retrieval-Augmented Generation (RAG).

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Problem Statement](#-problem-statement)
- [Key Features](#-key-features)
- [How It Works](#-how-it-works)
- [System Architecture](#-system-architecture)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [API Documentation](#-api-documentation)
- [Installation and Setup](#-installation-and-setup)
- [RAG Implementation](#-rag-implementation)
- [Future Enhancements](#-future-enhancements)
- [Learning Outcomes](#-learning-outcomes)
- [Author](#-author)

## 🎯 Overview

Finding the right career opportunity involves more than simply applying for jobs. Candidates need to understand their existing skills, interpret job requirements, recognize skill gaps, and continuously improve their profiles.

AI Career Intelligence Agent aims to simplify this process through AI-powered career analysis and document-grounded question answering.

## ❗ Problem Statement

Job seekers often face challenges such as:

- Understanding whether their resume matches a job description.
- Identifying technical skills missing from their profile.
- Knowing which technologies to learn next.
- Extracting meaningful insights from lengthy career documents.
- Finding structured guidance for improving their employability.

This project addresses these challenges through an intelligent, AI-powered career assistance platform.

## ✨ Key Features

### 1. Resume Analysis
- Upload PDF resumes.
- Extract resume content using PyMuPDF.
- Analyze candidate profiles using Google Gemini.
- Generate AI-powered resume insights.

### 2. Job Description Analysis
- Analyze job descriptions.
- Identify important technical skills and qualifications.
- Understand role-specific requirements.

### 3. Skill Gap Analysis
- Compare candidate skills with job requirements.
- Identify matching skills.
- Highlight missing and partially matching skills.
- Generate recommendations for skill improvement.

### 4. AI Question Answering
- Accept natural-language questions.
- Generate AI-powered responses using Gemini.

### 5. Retrieval-Augmented Generation (RAG)
- Upload and index PDF resumes.
- Extract text from PDF documents.
- Split documents into smaller chunks using LangChain.
- Generate semantic embeddings using Gemini.
- Store document embeddings in ChromaDB.
- Retrieve relevant chunks using semantic similarity search.
- Generate answers grounded in retrieved resume context.
- Support document-specific retrieval using unique document IDs.

### 6. Agentic AI (Planned)
- Multi-step career analysis workflows.
- Tool calling and task orchestration.
- Stateful workflows using LangGraph.
- Context-aware career assistance.

## 🔄 How It Works

The application currently supports the following workflows:

1. The candidate uploads a resume.
2. FastAPI receives and validates the PDF.
3. PyMuPDF extracts text from the document.
4. LangChain splits the extracted text into smaller chunks.
5. Gemini generates embeddings for each chunk.
6. ChromaDB stores the embeddings and associated document metadata.
7. The candidate submits a question about the resume.
8. The question is converted into an embedding.
9. ChromaDB retrieves relevant chunks from the selected document.
10. Gemini generates an answer using the retrieved context.

## 🏗️ System Architecture

### RAG Architecture

```text
                 USER
                   |
                   v
             FastAPI Backend
                   |
                   v
             Resume Upload
                   |
                   v
             PDF Validation
                   |
                   v
                PyMuPDF
             Text Extraction
                   |
                   v
            LangChain Chunking
                   |
                   v
            Gemini Embeddings
                   |
                   v
                ChromaDB
             Vector Storage
                   |
                   v
             Semantic Search
                   |
                   v
          Relevant Resume Chunks
                   |
                   v
             Gemini LLM
                   |
                   v
             Final Answer
```

### Overall Application Architecture

```text
                  USER
                    |
                    v
              FastAPI Backend
                    |
          +---------+----------+
          |         |          |
          v         v          v
       Resume     Job       Skill Gap
      Analysis  Analysis    Analysis
          |         |          |
          +---------+----------+
                    |
                    v
              Gemini API
                    |
                    v
             AI-Generated
                Insights

          RAG Document Pipeline
                    |
                    v
             PDF Processing
                    |
                    v
              Text Chunking
                    |
                    v
             Gemini Embeddings
                    |
                    v
                ChromaDB
                    |
                    v
             Semantic Retrieval
                    |
                    v
             Gemini Answer
```

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| AI / LLM | Google Gemini API |
| Embedding Model | Gemini Embeddings |
| Document Processing | PyMuPDF |
| Text Processing | LangChain Text Splitters |
| Vector Database | ChromaDB |
| API Server | Uvicorn |
| Configuration | Python-dotenv |
| API Testing | Swagger UI |
| Version Control | Git and GitHub |

### Planned Technologies

- LangGraph – Agentic AI workflows.
- MySQL – Persistent application data.
- React – Frontend development.
- Docker – Containerization.
- Cloud hosting – Deployment.

## 📁 Project Structure

```text
AI-Career-Intelligence-Agent/
│
├── main.py
│
├── chunking.py
├── embeddings.py
├── vector_store.py
├── rag_pipeline.py
│
├── .env
├── .gitignore
│
├── chroma_db/
├── venv/
└── rag-venv/
```

| File / Directory | Purpose |
|---|---|
| `main.py` | FastAPI application and REST endpoints |
| `chunking.py` | Splits documents into smaller text chunks |
| `embeddings.py` | Generates vector embeddings using Gemini |
| `vector_store.py` | Stores and retrieves document vectors using ChromaDB |
| `rag_pipeline.py` | Implements retrieval and context-grounded answer generation |
| `.env` | Stores API credentials |
| `chroma_db/` | Local persistent vector database |

**Note:** Virtual environments, `.env`, and the local ChromaDB database are generated locally and should not be committed to GitHub.

## 🔌 API Documentation

The backend currently exposes the following endpoints:

| Method | Endpoint | Functionality |
|---|---|---|
| GET | `/` | Application home |
| GET | `/health` | Health check |
| POST | `/upload-resume` | Upload and extract PDF resume content |
| POST | `/index-resume` | Extract, chunk, embed, and index a PDF resume |
| POST | `/ask-resume` | Ask questions using indexed resume context |
| POST | `/ask-ai` | Ask questions using Gemini |
| POST | `/analyze-resume` | Generate resume analysis |
| POST | `/analyze-job` | Analyze job descriptions |
| POST | `/analyze-skill-gap` | Compare resume skills with job requirements |

### RAG API Usage

**1. Index a resume**

Endpoint:

```http
POST /index-resume
```

Content type: `multipart/form-data`

Parameter:

- `file`: PDF resume.

Example successful response:

```json
{
  "document_id": "unique-document-id",
  "filename": "resume.pdf",
  "total_pages": 1,
  "chunks_indexed": 6,
  "message": "Resume indexed successfully in the vector database."
}
```

Save the returned `document_id` for subsequent questions.

**2. Ask questions about the resume**

Endpoint:

```http
POST /ask-resume
```

Content type: `application/json`

Request:

```json
{
  "document_id": "unique-document-id",
  "question": "What technical skills are mentioned in my resume?"
}
```

Example response:

```json
{
  "document_id": "unique-document-id",
  "question": "What technical skills are mentioned in my resume?",
  "answer": "Based on your resume context, ..."
}
```

### Interactive API Documentation

FastAPI automatically generates Swagger documentation.

After starting the backend, visit:

`http://127.0.0.1:8000/docs`

Use the interactive interface to explore and test API endpoints.

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.12
- Git
- Google Gemini API key

### 1. Clone the repository

```bash
git clone https://github.com/Shravani-Darshanam/AI-Career-Intelligence-Agent.git

cd AI-Career-Intelligence-Agent
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
py -3.12 -m venv rag-venv

.\rag-venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install fastapi uvicorn google-genai python-dotenv pymupdf python-multipart langchain-text-splitters chromadb
```

### 4. Configure API credentials

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Obtain an API key through Google AI Studio.

**Security:** Never commit `.env` or expose your API key publicly.

### 5. Start the application

```bash
python -m uvicorn main:app --reload
```

### 6. Open Swagger UI

Visit:

`http://127.0.0.1:8000/docs`

You can now upload a resume, index it, and ask questions about its contents.

## 🧠 RAG Implementation

The project implements a complete basic Retrieval-Augmented Generation pipeline.

| Stage | Implementation |
|---|---|
| Document Loading | PyMuPDF |
| Text Splitting | LangChain RecursiveCharacterTextSplitter |
| Embedding Generation | Gemini Embedding Model |
| Vector Storage | ChromaDB |
| Similarity Search | ChromaDB semantic retrieval |
| Context Preparation | Retrieved document chunks |
| Answer Generation | Google Gemini |

### Retrieval Workflow

```text
User Question
     |
     v
Generate Question Embedding
     |
     v
Search ChromaDB
     |
     v
Retrieve Relevant Chunks
     |
     v
Build Contextual Prompt
     |
     v
Send Context + Question to Gemini
     |
     v
Generate Grounded Answer
```

### Current RAG Capabilities

- PDF resume indexing.
- Document-specific vector retrieval.
- Semantic search.
- Context-grounded question answering.
- Unique document identifiers.
- Basic protection against unsupported claims through prompt instructions.

The RAG pipeline has been tested successfully through Swagger UI using an uploaded PDF resume, including a question about skills not mentioned in the document.

## 🚀 Future Enhancements

- LangGraph integration for multi-step agentic workflows.
- MySQL integration for persistent user and document metadata.
- React frontend for an interactive user experience.
- Multi-user document management and authentication.
- Improved retrieval using metadata filtering and reranking.
- Source references in generated answers.
- Job-specific resume matching and recommendations.
- Docker-based deployment.
- Cloud deployment.

## 📚 Learning Outcomes

Through this project, I am exploring and implementing:

- REST API development using FastAPI.
- PDF processing and document extraction.
- Generative AI integration using Google Gemini.
- Text chunking and semantic embeddings.
- Vector databases and similarity search.
- Retrieval-Augmented Generation (RAG).
- Backend application architecture.
- API testing using Swagger UI.
- Git and GitHub version control.

## 👩‍💻 Author

**Shravani Darshanam**

B.Tech Electronics and Communication Engineering

GitHub: [Shravani-Darshanam](https://github.com/Shravani-Darshanam)

---

⭐ If you find this project interesting, feel free to explore the repository and follow its development.
