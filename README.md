# 🤖 AI Career Intelligence Agent

**An AI-powered career assistant for resume intelligence, job analysis, skill gap identification, and personalized career guidance.**

AI Career Intelligence Agent is a full-stack-ready AI application designed to help candidates understand their career profiles, evaluate job opportunities, identify missing skills, and make informed career development decisions.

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

AI Career Intelligence Agent aims to simplify this process through AI-powered career analysis.

The application is being developed with the following capabilities:

- Resume intelligence and analysis.
- Job description understanding.
- Resume-to-job skill comparison.
- Personalized learning recommendations.
- Document-based question answering using RAG.
- Intelligent career assistance through agentic AI workflows.

## ❗ Problem Statement

Job seekers often face challenges such as:

- Understanding whether their resume matches a job description.
- Identifying technical skills missing from their profile.
- Knowing which technologies to learn next.
- Extracting meaningful insights from lengthy career documents.
- Finding structured guidance for improving their employability.

This project aims to address these challenges through an intelligent, AI-powered career assistance platform.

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
- Designed to evolve into document-grounded career assistance.

### 5. Retrieval-Augmented Generation (RAG)
- Split documents into smaller chunks.
- Generate semantic embeddings using Gemini.
- Store embeddings in ChromaDB.
- Retrieve relevant information using semantic search.
- Build toward context-grounded AI responses.

### 6. Agentic AI (Planned)
- Multi-step career analysis workflows.
- Tool calling and task orchestration.
- Stateful workflows using LangGraph.
- Context-aware career assistance.

## 🔄 How It Works

The application is being developed around the following workflow:

1. The candidate uploads a resume or provides career information.
2. The backend extracts and processes the information.
3. Gemini analyzes resumes and job descriptions.
4. The system compares candidate skills with job requirements.
5. The RAG pipeline processes documents and retrieves relevant information.
6. AI-generated insights and recommendations are returned to the candidate.

## 🏗️ System Architecture

```text
                 USER
                   |
                   v
          FastAPI REST Backend
                   |
          +--------+---------+
          |                  |
          v                  v
    Resume Processing    Job Analysis
          |                  |
          v                  v
       PyMuPDF          Gemini API
          |                  |
          +--------+---------+
                   |
                   v
           Career Intelligence
                   |
          +--------+---------+
          |                  |
          v                  v
      RAG Pipeline       AI Analysis
          |                  |
          v                  |
     Text Chunking           |
          |                  |
          v                  |
   Gemini Embeddings         |
          |                  |
          v                  |
       ChromaDB               |
          |                  |
          v                  |
   Semantic Retrieval        |
          |                  |
          +--------+---------+
                   |
                   v
          AI-Generated Insights
```

*The architecture represents the overall development direction. Some integrations are still in progress.*

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| AI / LLM | Google Gemini API |
| Embedding Model | Gemini Embeddings |
| Document Processing | PyMuPDF |
| Text Processing | LangChain |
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
| `.env` | Stores API credentials |
| `chroma_db/` | Local persistent vector database |

*Virtual environments and the local vector database are generated locally and are not committed to GitHub.*

## 🔌 API Documentation

The backend currently exposes the following endpoints:

| Method | Endpoint | Functionality |
|---|---|---|
| GET | `/` | Application home |
| GET | `/health` | Health check |
| POST | `/upload-resume` | Upload and process PDF resumes |
| POST | `/ask-ai` | Ask questions using Gemini |
| POST | `/analyze-resume` | Generate resume analysis |
| POST | `/analyze-job` | Analyze job descriptions |
| POST | `/analyze-skill-gap` | Compare resume skills with job requirements |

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
pip install fastapi uvicorn google-genai python-dotenv pymupdf python-multipart langchain-text-splitters chromadb
```

### 4. Configure API credentials

Create a `.env` file in the root directory:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Obtain an API key through Google AI Studio.

**Security:** Never commit `.env` or expose your API
