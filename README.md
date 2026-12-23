# DocuMind AI – AI Document Assistant

An AI-powered document assistant that allows users to upload PDF documents, ask questions, generate summaries, and compare documents using Large Language Models (LLMs) and Retrieval-Augmented Generation (RAG).

## Project Overview

DocuMind AI helps users understand large PDF documents without manually searching through every page.

Users can upload PDF files, ask questions in natural language, generate document summaries, and compare two PDF documents.

The application uses a local LLM through Ollama and a vector database for semantic document retrieval.

## Features

- **PDF Upload:** Upload PDF documents through the application.
- **Document Listing:** View uploaded PDF documents.
- **AI Question Answering:** Ask questions about uploaded PDFs.
- **RAG Pipeline:** Retrieve relevant document chunks before generating answers.
- **Page Information:** Preserve page metadata for document references.
- **Document Summarization:** Generate summaries containing important information and key points.
- **PDF Comparison:** Compare two documents and identify similarities and differences.
- **PDF Preview:** Preview uploaded documents in the browser.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| React | Frontend development |
| Vite | Frontend development server and build |
| FastAPI | REST API development |
| LangChain | AI and document workflow integration |
| Ollama | Run LLMs locally |
| Llama 3.2 | Answer generation and summarization |
| Nomic Embed Text | Text embeddings |
| ChromaDB | Vector database |
| PyPDF | PDF text extraction |
| RecursiveCharacterTextSplitter | Document chunking |

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[PDF Processing]
    D --> E[Text Extraction]
    E --> F[Document Chunking]
    F --> G[Nomic Embeddings]
    G --> H[ChromaDB]
    H --> I[Similarity Search]
    I --> J[Relevant Document Context]
    J --> K[Ollama - Llama 3.2]
    K --> L[Generated Answer]
    L --> B
```

## How RAG Works

The application follows a Retrieval-Augmented Generation workflow.

1. The user uploads a PDF document.
2. PyPDF extracts text from each page.
3. RecursiveCharacterTextSplitter divides the text into smaller chunks.
4. Each chunk is converted into a vector embedding using `nomic-embed-text`.
5. ChromaDB stores the embeddings and document metadata.
6. When the user asks a question, the system searches for the four most relevant chunks.
7. The retrieved context is passed to Llama 3.2 through Ollama.
8. The generated answer is returned to the user.

**Chunking configuration:**
- Chunk size: 500 characters
- Chunk overlap: 50 characters
- Retrieved chunks: 4

## Project Structure

```text
AI_Document_Assistant/
│
├── backend/
│   ├── main.py
│   ├── pdf_processor.py
│   ├── chunking.py
│   ├── embedding.py
│   ├── database.py
│   ├── rag_pipeline.py
│   ├── summarizer.py
│   ├── document_comparison.py
│   └── test_*.py
│
├── frontend-react/
│   ├── public/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
├── frontend/
├── uploaded_pdfs/
├── chroma_db/
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

Install the following software:

- Python 3.12
- Node.js and npm
- Ollama
- Git

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI_Document_Assistant
```

### 2. Create a Python Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\Activate
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and Prepare Ollama Models

Make sure Ollama is installed and running.

Download the required models:

```bash
ollama pull llama3.2
ollama pull nomic-embed-text
```

### 5. Install Frontend Dependencies

```bash
cd frontend-react
npm install
```

### 6. Start the React Frontend

```bash
npm run dev
```

Frontend:

```text
http://localhost:5173
```

### 7. Start the FastAPI Backend

Open another terminal, navigate to the project root, activate the virtual environment, and run:

```bash
python -m uvicorn backend.main:app --reload --port 8000
```

Backend:

```text
http://localhost:8000
```

API Documentation:

```text
http://localhost:8000/docs
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check API status |
| GET | `/documents` | List uploaded PDFs |
| POST | `/upload` | Upload a PDF |
| POST | `/ask` | Ask questions about a PDF |
| POST | `/summarize` | Generate a PDF summary |
| POST | `/compare` | Compare two PDF documents |
| GET | `/files/{filename}` | Preview an uploaded PDF |

## Example Questions

After uploading a PDF, users can ask questions such as:

- What is the minimum opening balance for a savings account?
- What is the daily ATM withdrawal limit?
- Summarize this document.
- What are the important rules mentioned in this policy?

## AI Models

**LLM:** Llama 3.2

**Embedding Model:** nomic-embed-text

Both models are run locally using Ollama.

## Security and Data Handling

- Environment files and secrets should not be committed to GitHub.
- Virtual environments and generated vector database files are excluded from version control.
- Uploaded PDF documents are excluded from the public repository.
- Only PDF file extensions are accepted by the upload endpoint.

Do not upload confidential or private documents to a public repository.

## Future Improvements

- Secure user authentication and authorization.
- Database-backed chat history.
- Support for additional document formats.
- Improved retrieval accuracy using hybrid search and reranking.
- More advanced RAG evaluation.
- Production deployment and scalability improvements.

## Author

**Akshata Mallappa Kamble**

GitHub: https://github.com/akshatakamble244-hub

LinkedIn: https://www.linkedin.com/in/akshata-kamble-a100b8384/

---

*DocuMind AI – Making document understanding faster and easier with Generative AI.*