
from langchain_ollama import ChatOllama
from backend.pdf_processor import extract_text_from_pdf


def summarize_pdf(pdf_path):

    # Step 1: Extract PDF text
    data = extract_text_from_pdf(pdf_path)

    # Step 2: Combine all pages
    full_text = ""

    for item in data:
        full_text += item["text"] + "\n"

    # Step 3: Load Llama model
    llm = ChatOllama(
        model="llama3.2",
        temperature=0
    )

    # Step 4: Create summary
    prompt = f"""
    Summarize the following document.

    Include:
    1. Main points
    2. Important information
    3. Key rules and policies

    Document:
    {full_text}
    """

    response = llm.invoke(prompt)

    return response.content
