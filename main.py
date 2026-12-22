
from fastapi import FastAPI, UploadFile, File, HTTPException
import pymupdf

app = FastAPI(
    title="AI Career Intelligence Agent",
    description="AI-powered career analysis platform",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Our AI Career Agent is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post("/upload-resume")
async def upload_resume(file: UploadFile = File(...)):

    # 1. Validate file extension
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    # 2. Read uploaded file
    contents = await file.read()

    if not contents:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    # 3. Validate PDF signature
    if not contents.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    try:
        # 4. Open PDF from memory
        pdf = pymupdf.open(
            stream=contents,
            filetype="pdf"
        )

        # 5. Extract text from all pages
        extracted_text = ""

        for page in pdf:
            extracted_text += page.get_text() + "\n"

        total_pages = len(pdf)
        pdf.close()

        # 6. Return extracted information
        return {
            "filename": file.filename,
            "total_pages": total_pages,
            "extracted_text": extracted_text.strip(),
            "message": "Resume uploaded and processed successfully."
        }

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read the PDF. Please upload a valid PDF."
        )

    finally:
        await file.close()
