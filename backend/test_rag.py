
from backend.rag_pipeline import get_rag_answer

question =  "What is the company CEO's name?"


answer = get_rag_answer(question)

print("\nQuestion:", question)
print("\nAI Answer:", answer)
