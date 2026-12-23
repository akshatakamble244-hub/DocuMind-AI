
from backend.document_comparison import compare_documents

pdf1 = "uploaded_pdfs/Company_Policy.pdf"
pdf2 = "uploaded_pdfs/Employee_Policy.pdf"

result = compare_documents(pdf1, pdf2)

print("\nDOCUMENT COMPARISON")
print("----------------------------")
print(result)
