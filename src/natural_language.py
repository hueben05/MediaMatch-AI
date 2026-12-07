import os
from functools import lru_cache

import numpy as np
import pandas as pd
import requests
from sklearn.metrics.pairwise import cosine_similarity


@lru_cache(maxsize=1)
def get_local_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer("BAAI/bge-small-en-v1.5")


class EmbeddingModel:
    def encode(self, sentences):
        backend = os.getenv("BGE_BACKEND", "local")

        if backend == "local":
            return get_local_model().encode(sentences)

        if backend != "cloudflare":
            raise ValueError("Invalid BGE backend")

        account_id = os.environ["CLOUDFLARE_ACCOUNT_ID"]
        token = os.environ["CLOUDFLARE_API_TOKEN"]

        url = (
            f"https://api.cloudflare.com/client/v4/accounts/"
            f"{account_id}/ai/run/@cf/baai/bge-small-en-v1.5"
        )

        response = requests.post(
            url,
            headers={"Authorization": f"Bearer {token}"},
            json={"text": sentences, "pooling": "cls"},
            timeout=60
        )

        response.raise_for_status()

        embeddings = np.array(
            response.json()["result"]["data"],
            dtype=np.float32
        )

        if embeddings.shape != (len(sentences), 384):
            raise ValueError("Invalid embedding dimensions")

        return embeddings


model = EmbeddingModel()

df = pd.read_csv("data/cleaned/anime_with_metadata.csv")


def recommend_from_request(sentence):
    request_embedding = model.encode([sentence])
    anime_embeddings = np.load("data/cleaned/bge_embeddings.npy")

    similarities = cosine_similarity(
        request_embedding, anime_embeddings
    ).flatten()

    ranked = similarities.argsort()[::-1]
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