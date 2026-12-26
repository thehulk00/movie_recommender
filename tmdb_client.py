import os
import requests

TMDB_BASE = "https://api.themoviedb.org/3"
TMDB_IMG = "https://image.tmdb.org/t/p/w500"

GENRE_MAP = {
    "Action": 28,
    "Adventure": 12,
    "Animation": 16,
    "Comedy": 35,
    "Crime": 80,
    "Drama": 18,
    "Family": 10751,
    "Fantasy": 14,
    "Horror": 27,
    "Mystery": 9648,
    "Romance": 10749,
    "Sci-Fi": 878,
    "Thriller": 53,
}

LANG_MAP = {
    "Any": "",
    "English": "en",
    "Hindi": "hi",
    "Marathi": "mr",
    "Korean": "ko",
    "Japanese": "ja",
    "Telugu": "te",
    "Tamil": "ta",
}

MOOD_PRESETS = {
    "mind_bending": {"genres": [878, 9648, 53], "sort_by": "vote_average.desc", "min_votes": 500},
    "adrenaline": {"genres": [28, 12], "sort_by": "popularity.desc", "min_votes": 200},
    "feel_good": {"genres": [35, 10751, 10749], "sort_by": "popularity.desc", "min_votes": 150},
    "emotional": {"genres": [18, 10749], "sort_by": "vote_average.desc", "min_votes": 300},
    "dark_edge": {"genres": [27, 53, 80], "sort_by": "popularity.desc", "min_votes": 200},
}


def _genre_names(genre_ids: list[int]) -> str:
    inv = {v: k for k, v in GENRE_MAP.items()}
    names = [inv[g] for g in genre_ids if g in inv]
    return " ".join(names) if names else "Cinema"


def discover_movies(
    mood: str = "mind_bending",
    genre: str = "Any",
    language: str = "Any",
    era: str = "any",
    min_rating: float = 6.5,
    page: int = 1,
) -> dict:
    api_key = os.getenv("TMDB_API_KEY", "").strip()
    if not api_key:
        return {"source": "local_fallback", "movies": []}

    preset = MOOD_PRESETS.get(mood, MOOD_PRESETS["mind_bending"])
    genre_ids = []
    if genre != "Any" and genre in GENRE_MAP:
        genre_ids.append(GENRE_MAP[genre])
    else:
        genre_ids.extend(preset["genres"])

    params = {
        "api_key": api_key,
        "include_adult": "false",
        "page": max(1, min(page, 20)),
        "sort_by": preset["sort_by"],
        "vote_count.gte": preset["min_votes"],
        "vote_average.gte": min_rating,
    }
    if genre_ids:
        params["with_genres"] = ",".join(str(x) for x in genre_ids)

    lang_code = LANG_MAP.get(language, "")
    if lang_code:
        params["with_original_language"] = lang_code

    if era == "2020s":
        params["primary_release_date.gte"] = "2020-01-01"
    elif era == "2010s":
        params["primary_release_date.gte"] = "2010-01-01"
        params["primary_release_date.lte"] = "2019-12-31"
    elif era == "classics":
        params["primary_release_date.lte"] = "2009-12-31"

    resp = requests.get(f"{TMDB_BASE}/discover/movie", params=params, timeout=10)
    resp.raise_for_status()
    payload = resp.json()

    movies = []
    for item in payload.get("results", []):
        release = item.get("release_date") or ""
        year = int(release[:4]) if len(release) >= 4 and release[:4].isdigit() else 0
        poster_path = item.get("poster_path")
        movies.append({
            "tmdb_id": item["id"],
            "title": item.get("title") or item.get("original_title") or "Untitled",
            "genre": _genre_names(item.get("genre_ids") or []),
            "year": year,
            "imdb_rating": round(float(item.get("vote_average") or 0), 1),
            "language": (item.get("original_language") or "en").upper(),
            "overview": item.get("overview") or "No synopsis available.",
            "poster_url": f"{TMDB_IMG}{poster_path}" if poster_path else "",
        })

    return {
        "source": "tmdb",
        "page": payload.get("page", 1),
        "total_pages": payload.get("total_pages", 1),
        "movies": movies,
    }