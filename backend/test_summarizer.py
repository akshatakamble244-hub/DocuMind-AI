
from backend.summarizer import summarize_pdf

pdf_path = "uploaded_pdfs/Company_Policy.pdf"

summary = summarize_pdf(pdf_path)

print("\nPDF SUMMARY")
print("-------------------")
print(summary)
