
from langchain_ollama import ChatOllama

from backend.database import create_vector_database
from backend.pdf_processor import extract_text_from_pdf
from backend.chunking import split_text_into_chunks


def get_rag_answer(
    question,
    pdf_path="uploaded_pdfs/Company_Policy.pdf"
):

    # Step 1: Extract PDF text
    data = extract_text_from_pdf(pdf_path)

    if not data:
        return "No readable text found in this PDF."

    # Step 2: Split text into chunks
    chunks = split_text_into_chunks(data)

    if not chunks:
        return "No readable information found in this PDF."

    # Step 3: Create or load PDF-specific vector database
    vector_db = create_vector_database(
        chunks,
        pdf_path
    )

    # Step 4: Search relevant information
    results = vector_db.similarity_search(
        question,
        k=4
    )

    if not results:
        return "I don't know based on the provided document."

    # Step 5: Prepare context with page numbers
    context = ""

    for result in results:

        context += (
            f"\nPage: {result.metadata.get('page', 'Unknown')}\n"
            f"Content: {result.page_content}\n"
        )

    # Step 6: Load Ollama LLM
    llm = ChatOllama(
        model="llama3.2",
        temperature=0
    )

    # Step 7: Create prompt
    prompt = f"""
You are a professional AI Document Assistant.

Answer the user's question using ONLY the information
available in the provided document context.

Rules:
1. Never invent information.
2. Do not use outside knowledge.
3. If the answer is unavailable, say:
   "I don't know based on the provided document."
4. Mention the correct page number.
5. Give a clear and simple answer.

Document Context:
{context}

User Question:
{question}

Answer:
"""

    # Step 8: Generate answer
    response = llm.invoke(prompt)

    return response.content
