from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

docs = [
    "python flask developer with sql experience",
    "python developer needs flask and sql",
    "java spring boot developer with oracle experience",
]

vectorizer = TfidfVectorizer()
matrix = vectorizer.fit_transform(docs)

print("Words learned:", list(vectorizer.get_feature_names_out()))
print()
scores = cosine_similarity(matrix)
print("Doc1 vs Doc2 (both Python):", round(scores[0][1], 2))
print("Doc1 vs Doc3 (Python vs Java):", round(scores[0][2], 2))