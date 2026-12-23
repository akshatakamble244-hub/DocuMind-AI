
import os
import hashlib

from langchain_chroma import Chroma
from backend.embedding import get_embedding_model


PERSIST_DIRECTORY = "./chroma_db"


def create_vector_database(chunks, pdf_path):

    embeddings = get_embedding_model()

    # Create a unique collection for each PDF version
    absolute_path = os.path.abspath(pdf_path)

    file_hash = hashlib.sha256()

    file_hash.update(absolute_path.encode("utf-8"))

    with open(pdf_path, "rb") as pdf_file:
        for block in iter(lambda: pdf_file.read(1024 * 1024), b""):
            file_hash.update(block)

    collection_hash = file_hash.hexdigest()[:20]
    collection_name = f"pdf_{collection_hash}"

    # Connect to the PDF-specific collection
    vector_db = Chroma(
        collection_name=collection_name,
        embedding_function=embeddings,
        persist_directory=PERSIST_DIRECTORY
    )

    # Check whether document chunks already exist
    existing_data = vector_db.get()

    existing_ids = existing_data.get("ids", [])

    if not existing_ids:

        texts = [
            chunk["text"]
            for chunk in chunks
        ]

        metadatas = [
            {
                "page": chunk["page"],
                "source": absolute_path
            }
            for chunk in chunks
        ]

        ids = [
            hashlib.sha256(
                f"{absolute_path}_{index}_{chunk['page']}_{chunk['text']}".encode("utf-8")
            ).hexdigest()
            for index, chunk in enumerate(chunks)
        ]

        if texts:
            vector_db.add_texts(
                texts=texts,
                metadatas=metadatas,
                ids=ids
            )

    return vector_db
