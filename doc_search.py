import os
import numpy as np
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY"),
)

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL")
KB_FOLDER = os.getenv("KB_FOLDER")

#add embedding in the documents
def add_embeddings(documents):
    for document in documents:
        response = client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=document["text"]
        )
        document["embedding"] = response.data[0].embedding
    return documents

def cosine_similarity(vec1, vec2):
    dot_product = np.dot(vec1, vec2)
    norm_vec1 = np.linalg.norm(vec1)
    norm_vec2 = np.linalg.norm(vec2)
    return dot_product / (norm_vec1 * norm_vec2)

def get_embedding(test):
    response = client.embeddings.create(
        model=os.getenv("EMBEDDING_MODEL"), 
        input=test
    )

    return response.data[0].embedding

#load the documents
def load_documents(KB_FOLDER):
    documents = []

    for filename in sorted(os.listdir(KB_FOLDER)):
        if not filename.endswith(".txt"):
            continue

        path = os.path.join(KB_FOLDER, filename)
        with open(path, "r", encoding="utf-8") as f:
            documents.append({
                "source": filename,
                "text": f.read()
            })

    return documents

def search_documents(query, documents, top_k):
    query_vector = get_embedding(query)

    result = []
    for document in documents:
        score = cosine_similarity(query_vector, document["embedding"])
        result.append({
            "score": score,
            "source": document["source"],
            "text": document["text"],
            "size": len(document["text"])
        })
    result = sorted(result, key=lambda x: x["score"], reverse=True)
    return result[:top_k]

#test
def test(user_query, documents, top_k=3):
    print(f"User query: {user_query}\n")
    results = search_documents(user_query, documents, top_k)
    for result in results:
        print(f"Score: {result['score']:.4f} - {result['source']}, characters: {result['size']}")


documents = load_documents(KB_FOLDER)
documents = add_embeddings(documents)

print(f"we have embedded {len(documents)} documents")

user_query = "How many days i will get for maternity leave?"
test(user_query, documents, 3)