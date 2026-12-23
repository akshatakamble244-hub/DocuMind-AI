
from backend.pdf_processor import extract_text_from_multiple_pdfs

pdf_paths = [
    "uploaded_pdfs/Company_Policy.pdf",
    "uploaded_pdfs/Employee_Policy.pdf"
]

all_data = extract_text_from_multiple_pdfs(pdf_paths)

for item in all_data:
    print("\nSource:", item["source"])
    print("Page:", item["page"])
    print("Text:", item["text"])
    print("-------------------")

print("\nTotal pages extracted:", len(all_data))
