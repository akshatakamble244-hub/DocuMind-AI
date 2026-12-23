
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_text_into_chunks(extracted_data):

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = []

    for item in extracted_data:

        page_text = item["text"]

        split_texts = text_splitter.split_text(page_text)

        for chunk in split_texts:
            chunks.append({
                "page": item["page"],
                "text": chunk
            })

    return chunks
