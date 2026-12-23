
from backend.pdf_processor import extract_text_from_pdf
from backend.chunking import split_text_into_chunks
from backend.database import create_vector_database

# Step 1: Extract PDF text
data = extract_text_from_pdf("uploaded_pdfs/Company_Policy.pdf")

# Step 2: Create chunks
chunks = split_text_into_chunks(data)

# Step 3: Store chunks in ChromaDB
vector_db = create_vector_database(chunks)

print("PDF data stored successfully in ChromaDB!")

# Step 4: Test similarity search
results = vector_db.similarity_search(
    "How many annual leave days are available?",
    k=1
)

print("\nSearch Result:")
for result in results:
    print("Text:", result.page_content)
    print("Page:", result.metadata["page"])
