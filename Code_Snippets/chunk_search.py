import json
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
VECTOR_STORE_FILE = os.getenv("VECTOR_STORE_FILE")

#add embedding in the chunks
def add_embeddings(chunks):
    for chunk in chunks:
        vector = get_embedding(chunk["text"])
        chunk["vector"] = vector
    return chunks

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

def search_documents(query, chunks, top_k):
    query_vector = get_embedding(query)

    result = []
    for chunk in chunks:
        score = cosine_similarity(query_vector, chunk["vector"])
        result.append({
            "score": float(score),
            "source": chunk["source"],
            "text": chunk["text"],
            "size": len(chunk["text"])
        })
    result = sorted(result, key=lambda x: x["score"], reverse=True)
    return result[:top_k]

#test
def test(user_query, chunks, top_k=3):
    print(f"User query: {user_query}\n")
    results = search_documents(user_query, chunks, top_k)
    for result in results:
        print(f"Score: {result['score']:.4f} - {result['source']}, characters: {result['size']}")\
        
#takes one file and create multiple chunks
def chunk_document(document):
    chunks = []
    chunk_id = 0
    for part in document["text"].split("\n\n"):
        part = part.strip()
        if part:
            chunks.append(
                {
                    "source": document["source"],
                    "chunk_id": chunk_id,
                    "text": part,
                }
            )
            chunk_id += 1
    return chunks

def create_chunks():  
    documents = load_documents(KB_FOLDER)
    chunks = []

    for document in documents:
        chunks.extend(chunk_document(document))
    return chunks

def save_vector_store(chunks):
    with open(VECTOR_STORE_FILE, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=4)

def load_vector_store():
    with open(VECTOR_STORE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

#Let's start testing
chunks = []

if os.path.exists(VECTOR_STORE_FILE):
    chunks = load_vector_store()
    print(f"Loaded {len(chunks)} chunks from the vector store file {VECTOR_STORE_FILE}")
else :
    chunks = create_chunks()
    chunks = add_embeddings(chunks)
    save_vector_store(chunks)
    print(f"Created and embedded {len(chunks)} chunks and saved to the vector store file {VECTOR_STORE_FILE}")

print(f"we have embedded {len(chunks)} chunks")

user_query = "What are the benefits of Maternity leave ?"
test(user_query, chunks, 3)