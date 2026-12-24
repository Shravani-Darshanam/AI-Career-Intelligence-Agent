# CareerIQ — AI Career Intelligence Agent

An AI-powered career intelligence platform for resume analysis, job description analysis, skill gap identification, and personalized career guidance.

CareerIQ combines Generative AI, Retrieval-Augmented Generation (RAG), and agent workflows to help candidates understand their professional profiles and make informed career development decisions.

## Overview

CareerIQ is a full-stack AI application with a React frontend and Python FastAPI backend.

Users can upload resumes, analyze job descriptions, identify skill gaps, interact with an AI career assistant, and manage their conversations through an authenticated workspace.

The application uses Google Gemini for AI-powered analysis and generation, ChromaDB for vector storage, and LangGraph for conversational agent workflows.

## Key Features

### 1. AI Career Assistant
- AI-powered career-related conversations.
- LangGraph-based conversational workflow.
- Conversation history and thread management.
- Context-aware responses using the RAG pipeline.

### 2. Resume Analyzer
- Upload PDF resumes.
- Extract resume text.
- Analyze technical skills, experience, and profile information.
- Generate AI-powered resume insights.

### 3. Job Analysis
- Analyze job descriptions.
- Identify important skills and qualifications.
- Generate structured job-related insights.

### 4. Skill Gap Analysis
- Compare resume skills against job requirements.
- Identify missing or underrepresented skills.
- Generate recommendations for skill development.

### 5. Authentication
- User registration and login.
- JWT-based authentication.
- Password hashing.
- Google Sign-In integration.

### 6. Conversation History
- View previous conversations.
- Open saved conversation threads.
- Delete conversations.

### 7. Settings
- View account information.
- View account creation details.
- Manage the authenticated session through logout.

## Technology Stack

| Category | Technology |
|---|---|
| Frontend | React 19 |
| Frontend tooling | Vite |
| Backend | Python, FastAPI |
| AI model | Google Gemini |
| Agent framework | LangGraph |
| RAG framework | LangChain Core, LangChain Text Splitters |
| Vector database | ChromaDB |
| Embeddings | Google Gemini Embeddings |
| Document processing | PyMuPDF |
| Application database | SQLite |
| Agent checkpointing | LangGraph SQLite Checkpointer |
| Authentication | JWT, pwdlib, Google Authentication |
| Rate limiting | SlowAPI |
| API server | Uvicorn |
| Version control | Git and GitHub |

## System Architecture

```text
                 USER
                   |
                   v
           React Frontend
             (CareerIQ)
                   |
                   v
            FastAPI Backend
                   |
          +--------+---------+
          |        |         |
          v        v         v
       Resume     Job     Skill Gap
      Analysis  Analysis  Analysis
          |        |         |
          +--------+---------+
                   |
                   v
              Gemini API
                   |
                   v
            AI-Generated
               Insights


          AI Career Assistant
                   |
                   v
             LangGraph Agent
                   |
          +--------+---------+
          |                  |
          v                  v
      RAG Pipeline       SQLite
          |             Checkpointing
          v
       ChromaDB
          |
          v
    Relevant Document
        Context
          |
          v
      Gemini LLM
          |
          v
     AI Response
```

## RAG Implementation

CareerIQ implements a Retrieval-Augmented Generation pipeline for document-grounded question answering.

### Document Indexing

```text
PDF Resume
    |
    v
PDF Text Extraction
    |
    v
Text Chunking
    |
    v
Gemini Embeddings
    |
    v
ChromaDB Vector Storage
```

### Retrieval and Answer Generation

```text
User Question
    |
    v
Generate Query Embedding
    |
    v
Search ChromaDB
    |
    v
Retrieve Relevant Chunks
    |
    v
Prepare Contextual Prompt
    |
    v
Send Context + Question to Gemini
    |
    v
Generate Answer
```

### RAG Components

| Stage | Implementation |
|---|---|
| Document extraction | PyMuPDF |
| Text splitting | RecursiveCharacterTextSplitter |
| Embedding generation | Google Gemini |
| Vector storage | ChromaDB |
| Semantic retrieval | ChromaDB |
| Context preparation | Retrieved document chunks |
| Answer generation | Google Gemini |

## Agent Workflow

The AI Career Assistant uses LangGraph to organize its conversational workflow.

The project uses:
- StateGraph for defining the workflow.
- Message-based state management.
- SQLite checkpointing for conversation state persistence.
- Gemini for AI-generated responses.
- RAG integration for document-grounded answers.

## Project Structure

```text
AI-Career-Intelligence-Agent/
│
├── main.py
├── agent.py
├── auth.py
├── auth_routes.py
├── config.py
├── database.py
├── rate_limiter.py
│
├── chunking.py
├── embeddings.py
├── vector_store.py
├── rag_pipeline.py
│
├── job_analysis.py
├── skill_gap.py
│
├── requirements.txt
├── .gitignore
├── README.md
│
├── tests/
│
└── frontend/
    ├── package.json
    ├── package-lock.json
    ├── index.html
    ├── public/
    └── src/
        ├── App.jsx
        ├── App.css
        ├── CareerAnalysis.jsx
        ├── HistoryPage.jsx
        ├── SettingsPage.jsx
        └── assets/
```

### Important Backend Modules

| File | Responsibility |
|---|---|
| `main.py` | FastAPI application and API endpoints |
| `agent.py` | LangGraph conversational agent |
| `auth.py` | Authentication utilities and JWT handling |
| `auth_routes.py` | Registration, login, Google authentication, and user information |
| `database.py` | SQLite database operations |
| `config.py` | Environment configuration |
| `rate_limiter.py` | API rate-limiting configuration |
| `chunking.py` | Splits extracted documents into chunks |
| `embeddings.py` | Generates document embeddings |
| `vector_store.py` | ChromaDB storage and retrieval |
| `rag_pipeline.py` | Retrieval and context-grounded answer generation |
| `job_analysis.py` | Job description analysis |
| `skill_gap.py` | Resume-to-job skill gap analysis |

## API Documentation

FastAPI provides interactive API documentation through Swagger UI.

### Application Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application home |
| GET | `/health` | Health check |
| POST | `/conversations` | Create a conversation |
| POST | `/conversations/{thread_id}/messages` | Add a conversation message |
| GET | `/conversations` | Retrieve conversations |
| GET | `/conversations/{thread_id}` | Retrieve a conversation |
| DELETE | `/conversations/{thread_id}` | Delete a conversation |
| POST | `/upload-resume` | Upload and extract a resume |
| POST | `/index-resume` | Index a resume in the vector database |
| POST | `/ask-resume` | Ask questions about an indexed resume |
| POST | `/ask-ai` | Ask the AI assistant |
| POST | `/analyze-resume` | Analyze a resume |
| POST | `/analyze-job` | Analyze a job description |
| POST | `/analyze-skill-gap` | Perform skill gap analysis |

### Authentication Endpoints

The authentication router provides:

| Method | Route | Description |
|---|---|---|
| POST | `/register` | Register a user |
| POST | `/login` | Authenticate a user |
| POST | `/google` | Google Sign-In |
| GET | `/me` | Retrieve authenticated user information |

The authentication routes are mounted through the application's authentication router.

### Interactive API Documentation

After starting the backend, open:

`http://127.0.0.1:8000/docs`

## Installation and Setup

### Prerequisites

- Python 3.12 (recommended)
- Node.js and npm
- Git
- Google Gemini API key
- Google OAuth client ID for Google Sign-In

### 1. Clone the repository

```bash
git clone https://github.com/Shravani-Darshanam/AI-Career-Intelligence-Agent.git

cd AI-Career-Intelligence-Agent
```

### 2. Create a Python virtual environment

Windows PowerShell:

```powershell
py -3.12 -m venv rag-venv

.\rag-venv\Scripts\Activate.ps1
```

### 3. Install backend dependencies

Install the dependencies listed in `requirements.txt`:

```powershell
python -m pip install -r requirements.txt
```

If the dependency file is incomplete, install the project's direct dependencies before starting the application. Keep `requirements.txt` synchronized with the working environment.

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
GEMINI_API_KEY=your_gemini_api_key
JWT_SECRET_KEY=your_long_random_secret
GOOGLE_CLIENT_ID=your_google_oauth_client_id
```

Replace the placeholders with your own credentials.

- `GEMINI_API_KEY` is used for Gemini API access.
- `JWT_SECRET_KEY` is used for signing authentication tokens.
- `GOOGLE_CLIENT_ID` is used for Google authentication.

Never commit `.env` or expose API credentials in source code, screenshots, or public repositories.

### 5. Start the backend

From the project root, with `rag-venv` activated:

```powershell
python -m uvicorn main:app --reload
```

Backend address:

`http://127.0.0.1:8000`

### 6. Install frontend dependencies

Open a second terminal:

```powershell
cd frontend

npm install
```

### 7. Start the frontend

```powershell
npm run dev
```

Open the local Vite URL displayed in the terminal. The default address is:

`http://localhost:5173/`

### 8. Build the frontend

To verify the production frontend build:

```powershell
npm run build
```

## Database and Local Storage

CareerIQ uses SQLite for application data and LangGraph checkpoint persistence.

ChromaDB stores document embeddings for semantic retrieval.

These databases and their local storage directories are generated during application use. They should not be committed to the public repository.

## Security Considerations

- API credentials are loaded through environment variables.
- Authentication uses JWT.
- Passwords are handled through password-hashing utilities.
- Authentication endpoints include rate-limiting protection.
- Local database files and environment files should remain outside version control.

Do not upload confidential personal documents or real user data to a public repository.

## Verification

The project has undergone local development checks, including:

- Python module compilation.
- Backend startup.
- Frontend development startup.
- Frontend production build.
- Resume analysis workflow.
- Job analysis workflow.
- Skill gap analysis workflow.
- Workspace page rendering.

These checks describe local development verification, not an independent production security audit or deployment certification.

## Future Enhancements

Potential improvements include:

- More advanced RAG retrieval and reranking.
- Source references in generated answers.
- Improved multi-user document isolation.
- Expanded automated testing.
- Better evaluation of AI-generated career recommendations.
- Docker-based deployment.
- Cloud deployment and production monitoring.

## Learning Outcomes

This project provides practical experience with:

- Full-stack application development.
- REST API design using FastAPI.
- React frontend development.
- Generative AI integration.
- Retrieval-Augmented Generation.
- Text chunking and vector embeddings.
- ChromaDB and semantic search.
- LangGraph agent workflows.
- SQLite database operations.
- JWT authentication and Google Sign-In.
- API testing and Git-based version control.

## Author

**Shravani Darshanam**

B.Tech — Electronics and Communication Engineering

GitHub: [Shravani-Darshanam](https://github.com/Shravani-Darshanam)

---

*CareerIQ — Turning career information into actionable insights.*