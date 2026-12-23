
from backend.embedding import get_embedding_model

# Load embedding model
embeddings = get_embedding_model()

# Convert text into vector
text = "Employees are eligible for 20 annual leave days."

vector = embeddings.embed_query(text)

print("Embedding generated successfully!")
print("Vector length:", len(vector))
print("First 5 values:", vector[:5])
