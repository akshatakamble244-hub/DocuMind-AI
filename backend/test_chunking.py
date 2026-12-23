
from backend.pdf_processor import extract_text_from_pdf
from backend.chunking import split_text_into_chunks

pdf_path = "uploaded_pdfs/Company_Policy.pdf"

# Step 1: Extract PDF text
data = extract_text_from_pdf(pdf_path)

# Step 2: Split text into chunks
chunks = split_text_into_chunks(data)

# Step 3: Display chunks
for i, chunk in enumerate(chunks, start=1):
    print("Chunk:", i)
    print("Page:", chunk["page"])
    print("Text:", chunk["text"])
    print("-------------------")
