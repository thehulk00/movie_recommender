import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def _build_tfidf(movies: list[dict]):
    corpus = [
        f"{m['genre']} {m['genre']} {m.get('director', '')} {m.get('language', '')} {m['overview']}"
        for m in movies
    ]
    vectorizer = TfidfVectorizer(stop_words="english")
    return vectorizer.fit_transform(corpus)


def recommend_movies(movies: list[dict], target_movie_id: int, top_n: int = 6) -> list[dict]:
    if not movies:
        return []

    id_to_idx = {m["id"]: idx for idx, m in enumerate(movies)}
    if target_movie_id not in id_to_idx:
        return []

    tfidf_matrix = _build_tfidf(movies)
    target_idx = id_to_idx[target_movie_id]
    scores = cosine_similarity(tfidf_matrix[target_idx], tfidf_matrix).flatten()

    ranked = []
    for idx, score in enumerate(scores):
        if idx == target_idx:
            continue
        item = dict(movies[idx])
        item["similarity_pct"] = round(float(score) * 100, 1)
        ranked.append(item)

    ranked.sort(key=lambda x: (x["similarity_pct"], x["imdb_rating"]), reverse=True)
    return ranked[:top_n]


def recommend_for_user(movies: list[dict], top_n: int = 6) -> list[dict]:
    if not movies:
        return []

    liked_indices = [
        idx for idx, m in enumerate(movies)
        if m.get("my_rating") is not None and m["my_rating"] >= 4
    ]
    if not liked_indices:
        return []

    tfidf_matrix = _build_tfidf(movies)
    weights = np.array([movies[idx]["my_rating"] for idx in liked_indices], dtype=float)
    liked_vectors = tfidf_matrix[liked_indices].toarray()
    user_profile = np.average(liked_vectors, axis=0, weights=weights).reshape(1, -1)

    scores = cosine_similarity(user_profile, tfidf_matrix).flatten()
    rated_ids = {m["id"] for m in movies if m.get("my_rating") is not None}

    ranked = []
    for idx, score in enumerate(scores):
        if movies[idx]["id"] in rated_ids:
            continue
        item = dict(movies[idx])
        item["similarity_pct"] = round(float(score) * 100, 1)
        ranked.append(item)

    ranked.sort(key=lambda x: (x["similarity_pct"], x["imdb_rating"]), reverse=True)
    return ranked[:top_n]