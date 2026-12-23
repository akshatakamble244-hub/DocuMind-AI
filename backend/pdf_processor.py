
from pypdf import PdfReader


def extract_text_from_pdf(pdf_path):

    reader = PdfReader(pdf_path)

    extracted_data = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text()

        if text:
            extracted_data.append({
                "page": page_number,
                "text": text,
                "source": pdf_path
            })

    return extracted_data


def extract_text_from_multiple_pdfs(pdf_paths):

    all_data = []

    for pdf_path in pdf_paths:

        data = extract_text_from_pdf(pdf_path)

        all_data.extend(data)

    return all_data

