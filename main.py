
import os

import pymupdf
from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, HTTPException
from google import genai
from pydantic import BaseModel


# Load environment variables
load_dotenv()

# Read Gemini API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "GEMINI_API_KEY is missing. Please check your .env file."
    )

# Initialize Gemini client
client = genai.Client(api_key=api_key)


# Initialize FastAPI
app = FastAPI(
    title="AI Career Intelligence Agent",
    description="AI-powered career analysis platform",
    version="1.0.0"
)


# AI request model
class AIRequest(BaseModel):
    question: str


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Our AI Career Agent is running!"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# Resume upload and PDF text extraction
@app.post("/upload-resume")
async def upload_resume(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    contents = await file.read()

    if not contents:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    if not contents.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    try:
        pdf = pymupdf.open(
            stream=contents,
            filetype="pdf"
        )

        extracted_text = ""

        for page in pdf:
            extracted_text += page.get_text() + "\n"

        total_pages = len(pdf)
        pdf.close()

        return {
            "filename": file.filename,
            "total_pages": total_pages,
            "extracted_text": extracted_text.strip(),
            "message": "Resume uploaded and processed successfully."
        }

    except Exception as e:
        print("PDF processing error:", repr(e))

        raise HTTPException(
            status_code=400,
            detail="Unable to read the PDF. Please upload a valid PDF."
        )

    finally:
        await file.close()


# Ask Gemini AI
@app.post("/ask-ai")
def ask_ai(request: AIRequest):

    try:
        print("1. Sending request to Gemini...")

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=request.question
        )

        print("2. Gemini response received!")

        return {
            "question": request.question,
            "answer": response.text
        }

    except Exception as e:
        print("Gemini error:", repr(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
