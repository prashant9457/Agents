import numpy as np
from test_embedding import get_embedding 

def cosine_similarity(vec1, vec2):
    """Calculate the cosine similarity between two vectors."""
    dot_product = np.dot(vec1, vec2)
    norm_vec1 = np.linalg.norm(vec1)
    norm_vec2 = np.linalg.norm(vec2)
    return dot_product / (norm_vec1 * norm_vec2)

text1 = "A cute teddy bear is reading"
text2 = "A small bear is reading a book"
text3 = "A dog is playing in the park"

embedding1 = get_embedding(text1)
embedding2 = get_embedding(text2)   
embedding3 = get_embedding(text3)

similarity_1_2 = cosine_similarity(embedding1, embedding2)
similarity_1_3 = cosine_similarity(embedding1, embedding3)

print(f"Cosine similarity between text1 and text2: {similarity_1_2:.4f}")
print(f"Cosine similarity between text1 and text3: {similarity_1_3:.4f}")
