import numpy as np
from fastembed import TextEmbedding

model = TextEmbedding("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

texts = [
    "Toner za laserski štampač HP 85A",
    "Kertridž za HP printer",
    "Kancelarijski papir A4, 500 listova",
    "Usluge implementacije softvera",
]
query = "potrošni materijal za štampanje"

vectors = list(model.embed(texts))
query_vector = list(model.embed([query]))[0]


def cosine(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


print("Dimenzija vektora:", len(query_vector))
print("Prvih 5 brojeva:", query_vector[:5])
print()

results = sorted(
    zip(texts, vectors),
    key=lambda pair: cosine(query_vector, pair[1]),
    reverse=True,
)
for text, vector in results:
    print(f"{cosine(query_vector, vector):.3f}  {text}")
