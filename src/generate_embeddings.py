import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

df = pd.read_csv("data/cleaned/anime_with_metadata.csv")

synopses = df["synopsis"]
synopses_list = synopses.tolist()

model = SentenceTransformer("BAAI/bge-small-en-v1.5")

anime_embeddings = model.encode(synopses_list)

np.save("data/cleaned/bge_embeddings.npy", anime_embeddings)