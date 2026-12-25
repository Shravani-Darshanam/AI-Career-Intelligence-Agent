# CareerIQ — AI Career Intelligence Agent

An AI-powered career intelligence platform that helps candidates analyze resumes, understand job requirements, identify skill gaps, and receive personalized career guidance.

CareerIQ combines Generative AI, Retrieval-Augmented Generation (RAG), and conversational agent workflows to turn career information into actionable insights.

## Live Application

- **Frontend:** [CareerIQ](https://ai-career-intelligence-agent-three.vercel.app)
- **Backend API:** [FastAPI Backend](https://careeriq-backend-7ca0.onrender.com)
- **Interactive API Documentation:** [Swagger UI](https://careeriq-backend-7ca0.onrender.com/docs)

*Note: The backend uses a free hosting instance and may take some time to respond after inactivity.*

## Overview

CareerIQ is a full-stack AI application built with React and FastAPI.

Users can:
- Upload and analyze PDF resumes.
- Analyze job descriptions.
- Identify skill gaps between their resumes and target roles.
- Ask questions about their resumes.
- Interact with an AI career assistant.
- Manage conversation history through an authenticated workspace.

Google Gemini powers AI generation, ChromaDB provides vector storage, and LangGraph organizes conversational workflows.

## Key Features

### 1. AI Career Assistant
- AI-powered career-related conversations.
- LangGraph-based conversational workflow.
- Context-aware responses using the RAG pipeline.
- Conversation history and thread management.

### 2. Resume Analyzer
- PDF resume upload.
- Resume text extraction using PyMuPDF.
- AI-powered resume analysis.
- Insights into skills and professional experience.

### 3. Job Description Analysis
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

### 6. Conversation Management
- View previous conversations.
- Retrieve saved conversation threads.
- Delete conversations.
- Persist conversational state using SQLite checkpointing.

### 7. Account Settings
- View account information.
- View account creation details.
- Log out of the authenticated session.

## Technology Stack

| Category | Technology |
|---|---|
| Frontend | React 19 |
| Frontend tooling | Vite |
| Backend | Python, FastAPI |
| AI model | Google Gemini |
| Agent framework | LangGraph |
| RAG components | LangChain Core, LangChain Text Splitters |
| Vector database | ChromaDB |
| Embeddings | Google Gemini Embeddings |
| PDF processing | PyMuPDF |
| Application database | SQLite |
| Agent checkpointing | LangGraph SQLite Checkpointer |
| Authentication | JWT, pwdlib, Google Authentication |
| Rate limiting | SlowAPI |
| API server | Uvicorn |
| Version control | Git and GitHub |
| Frontend hosting | Vercel |
| Backend hosting | Render |

## System Architecture

```text
                       USER
                         |
                         v
                  React Frontend
                      (Vite)
                         |
                         v
                  FastAPI Backend
                         |
              +----------+----------+
              |          |          |
              v          v          v
           Resume       Job      Skill Gap
          Analysis    Analysis    Analysis
              |          |          |
              +----------+----------+
                         |
                         v
                     Gemini API
                         |
                         v
                     AI Insights


              AI Career Assistant
                         |
                         v
                   LangGraph Agent
                         |
              +----------+----------+
              |                     |
              v                     v
          RAG Pipeline          SQLite
              |               Checkpointing
              v
           ChromaDB
              |
              v
        Relevant Context
              |
              v
           Gemini LLM
              |
              v
          AI Response
```

## Retrieval-Augmented Generation (RAG)

CareerIQ uses a RAG pipeline to retrieve relevant document information before generating answers.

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

Key components include:

- **StateGraph:** Defines the agent workflow.
- **Message-based state:** Maintains conversational messages.
- **SQLite checkpointing:** Persists conversation state.
- **Gemini:** Generates AI responses.
- **RAG integration:** Supplies retrieved document context for relevant questions.

## Project Structure

```text
AI-Career-Intelligence-Agent/
|
|-- .github/
|-- tests/
|
|-- main.py
|-- agent.py
|-- auth.py
|-- auth_routes.py
|-- config.py
|-- database.py
|-- rate_limiter.py
|
|-- chunking.py
|-- embeddings.py
|-- vector_store.py
|-- rag_pipeline.py
|
|-- job_analysis.py
|-- skill_gap.py
|
|-- requirements.txt
|-- .gitignore
|-- README.md
|
|-- frontend/
    |
    |-- package.json
    |-- package-lock.json
    |-- index.html
    |
    |-- src/
        |-- App.jsx
        |-- App.css
        |-- index.css
        |-- main.jsx
        |-- CareerAnalysis.jsx
        |-- GoogleSignInButton.jsx
        |-- HistoryPage.jsx
        |-- SettingsPage.jsx
        |-- assets/
```

### Important Backend Modules

| File | Responsibility |
|---|---|
| `main.py` | FastAPI application and API endpoints |
| `agent.py` | LangGraph conversational agent |
| `auth.py` | Authentication utilities and JWT handling |
| `auth_routes.py` | Registration, login, Google authentication, and user information |
| `database.py` | SQLite database operations |
| `config.py` | Environment configuration and validation |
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

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a user |
| POST | `/auth/login` | Authenticate a user |
| POST | `/auth/google` | Google Sign-In |
| GET | `/auth/me` | Retrieve authenticated user information |

**Swagger UI:** [Open API Documentation](https://careeriq-backend-7ca0.onrender.com/docs)

## Installation and Setup

### Prerequisites

- Python 3.12 or a compatible version.
- Node.js and npm.
- Git.
- Google Gemini API key.
- Google OAuth Client ID for Google Sign-In.

### 1. Clone the Repository

```bash
git clone https://github.com/Shravani-Darshanam/AI-Career-Intelligence-Agent.git

cd AI-Career-Intelligence-Agent
```

### 2. Create a Python Virtual Environment

Windows PowerShell:

```powershell
py -3.12 -m venv rag-venv

.\rag-venv\Scripts\Activate.ps1
```

### 3. Install Backend Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
JWT_SECRET_KEY=your_long_random_secret
GOOGLE_CLIENT_ID=your_google_oauth_client_id
```

Replace the placeholders with your own credentials.

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Google Gemini API access |
| `JWT_SECRET_KEY` | JWT signing secret; must be at least 32 bytes |
| `GOOGLE_CLIENT_ID` | Google authentication |

For the deployed frontend, configure the appropriate Vite variables in the hosting environment:

- `VITE_API_BASE_URL`
- `VITE_GOOGLE_CLIENT_ID`

Never commit `.env` files or expose API credentials in source code or public repositories.

### 5. Start the Backend

From the project root:

```powershell
python -m uvicorn main:app --reload
```

Backend address:

`http://127.0.0.1:8000`

### 6. Install Frontend Dependencies

Open another terminal:

```powershell
cd frontend

npm install
```

### 7. Start the Frontend

```powershell
npm run dev
```

Open the local Vite URL displayed in the terminal. The default is:

`http://localhost:5173/`

### 8. Build the Frontend

```powershell
npm run build
```

## Database and Storage

CareerIQ uses:

- **SQLite:** Application data and LangGraph checkpoint persistence.
- **ChromaDB:** Vector embeddings and semantic document retrieval.

Database files and generated vector-storage directories are created during application use. They should remain outside version control.

## Security Considerations

- API credentials are loaded through environment variables.
- Authentication uses JWT.
- Passwords are handled through password-hashing utilities.
- Authentication endpoints include rate-limiting protection.
- Environment files and local database files are excluded from version control.

Do not upload confidential personal documents or real user data to a public repository.

## Future Enhancements

Potential improvements include:

- Advanced RAG retrieval and reranking.
- Source references in generated answers.
- Improved multi-user document isolation.
- Expanded automated testing.
- Evaluation of AI-generated career recommendations.
- Docker-based deployment.
- Improved monitoring and observability.

## Learning Outcomes

Building CareerIQ provided practical experience with:

- Full-stack application development.
- REST API development using FastAPI.
- React frontend development.
- Generative AI integration.
- Retrieval-Augmented Generation.
- Text chunking and vector embeddings.
- ChromaDB and semantic search.
- LangGraph agent workflows.
- SQLite database operations.
- JWT authentication and Google Sign-In.
- Deployment using Vercel and Render.
- Git and GitHub version control.

## Author

**Shravani Darshanam**

B.Tech — Electronics and Communication Engineering

GitHub: [Shravani-Darshanam](https://github.com/Shravani-Darshanam)

---

*CareerIQ — Turning career information into actionable insights.*
