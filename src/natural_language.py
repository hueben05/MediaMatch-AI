import numpy as np
import pandas as pd

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer("BAAI/bge-small-en-v1.5")
df = pd.read_csv("data/cleaned/anime_with_metadata.csv")

def recommend_from_request(sentence):
    request_embedding = model.encode([sentence])
    anime_embeddings = np.load("data/cleaned/bge_embeddings.npy")
    similarities = cosine_similarity(request_embedding, anime_embeddings).flatten()
    ranked = (similarities.argsort())[::-1]
    top_five = ranked[0:5]
    recommendations = []
    for index in top_five:
        titleEn = df.iloc[index]["titleEn"]
        titleJp = df.iloc[index]["title"]
        if pd.isna(titleEn):
            recommendations.append(titleJp)
        else:
            recommendations.append(titleEn)
    return recommendations