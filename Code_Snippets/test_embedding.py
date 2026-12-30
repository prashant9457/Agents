from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

def get_embedding(test):
    response = client.embeddings.create(
        model=os.getenv("EMBEDDING_MODEL"), 
        input=test
    )

    return response.data[0].embedding
