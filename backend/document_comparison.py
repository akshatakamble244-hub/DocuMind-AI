
from langchain_ollama import ChatOllama
from backend.pdf_processor import extract_text_from_multiple_pdfs


def compare_documents(pdf_path_1, pdf_path_2):

    # Step 1: Extract text from both PDFs
    data = extract_text_from_multiple_pdfs([
        pdf_path_1,
        pdf_path_2
    ])

    # Step 2: Separate document text
    document_1 = ""
    document_2 = ""

    for item in data:

        if item["source"] == pdf_path_1:
            document_1 += item["text"] + "\n"

        elif item["source"] == pdf_path_2:
            document_2 += item["text"] + "\n"

    # Step 3: Load Llama model
    llm = ChatOllama(
        model="llama3.2",
        temperature=0
    )

    # Step 4: Compare both documents
    prompt = f"""
    Compare the following two documents.

    Explain:
    1. Similarities
    2. Differences
    3. Important points in each document

    Document 1:
    {document_1}

    Document 2:
    {document_2}

    Use only the information provided.
    Do not invent facts.
    """

    response = llm.invoke(prompt)

    return response.content
