import os
import shutil

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.rag_pipeline import get_rag_answer
from backend.summarizer import summarize_pdf
from backend.document_comparison import compare_documents


app = FastAPI(
    title="AI Document Assistant API",
    description="Upload, ask, summarize and compare PDF documents",
    version="2.0"
)

UPLOAD_DIR = "uploaded_pdfs"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# React frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Serve uploaded PDFs for browser preview
app.mount(
    "/files",
    StaticFiles(directory=UPLOAD_DIR),
    name="uploaded_files"
)


class QuestionRequest(BaseModel):
    question: str
    pdf_path: str


class SummaryRequest(BaseModel):
    pdf_path: str


class ComparisonRequest(BaseModel):
    pdf_path_1: str
    pdf_path_2: str


def validate_pdf_path(pdf_path):

    filename = os.path.basename(pdf_path)

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    safe_path = os.path.abspath(
        os.path.join(UPLOAD_DIR, filename)
    )

    allowed_directory = os.path.abspath(UPLOAD_DIR)

    if os.path.dirname(safe_path) != allowed_directory:
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF path."
        )

    if not os.path.isfile(safe_path):
        raise HTTPException(
            status_code=404,
            detail="PDF file not found."
        )

    return safe_path


@app.get("/")
def home():
    return {
        "message": "AI Document Assistant API is running!"
    }


@app.get("/documents")
def list_documents():

    documents = []

    for filename in os.listdir(UPLOAD_DIR):

        if filename.lower().endswith(".pdf"):

            file_path = os.path.join(
                UPLOAD_DIR,
                filename
            )

            documents.append({
                "filename": filename,
                "pdf_path": f"{UPLOAD_DIR}/{filename}",
                "preview_url": f"/files/{filename}",
                "size": os.path.getsize(file_path)
            })

    return {"documents": documents}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    filename = os.path.basename(file.filename)

    file_path = os.path.join(
        UPLOAD_DIR,
        filename
    )

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        return {
            "message": "PDF uploaded successfully!",
            "filename": filename,
            "pdf_path": f"{UPLOAD_DIR}/{filename}",
            "preview_url": f"/files/{filename}"
        }

    finally:
        await file.close()


@app.post("/ask")
def ask_question(request: QuestionRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    pdf_path = validate_pdf_path(request.pdf_path)

    answer = get_rag_answer(
        request.question,
        pdf_path
    )

    return {
        "question": request.question,
        "answer": answer
    }


@app.post("/summarize")
def summarize_document(request: SummaryRequest):

    pdf_path = validate_pdf_path(request.pdf_path)

    summary = summarize_pdf(pdf_path)

    return {
        "summary": summary
    }


@app.post("/compare")
def compare_documents_api(request: ComparisonRequest):

    pdf_path_1 = validate_pdf_path(request.pdf_path_1)
    pdf_path_2 = validate_pdf_path(request.pdf_path_2)

    if pdf_path_1 == pdf_path_2:
        raise HTTPException(
            status_code=400,
            detail="Please select two different PDFs."
        )

    result = compare_documents(
        pdf_path_1,
        pdf_path_2
    )

    return {
        "comparison": result
    }
