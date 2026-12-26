from functools import wraps
import os
from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from db import (
    add_movie,
    add_rating,
    create_user,
    delete_movie,
    fetch_all_movies,
    fetch_all_users,
    get_user_by_username,
    get_user_quiz,
    init_db,
    save_user_quiz,
)
from recommender import recommend_for_user, recommend_movies
from tmdb_client import discover_movies

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "movie-rec-secret-key-change-in-production")
init_db()

MOOD_KEYWORDS = {
    "mind_bending": "dream time space mystery twist illusion",
    "adrenaline": "action fight chase survival mission",
    "feel_good": "comedy friendship romance vacation fun",
    "emotional": "drama family redemption life story",
    "dark_edge": "crime killer thriller mystery suspense",
}


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login_page"))
        return fn(*args, **kwargs)
    return wrapper


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login_page"))
        if session.get("role") != "admin":
            return redirect(url_for("user_dashboard"))
        return fn(*args, **kwargs)
    return wrapper


def _in_era(year: int, era: str) -> bool:
    if era == "2020s":
        return year >= 2020
    if era == "2010s":
        return 2010 <= year <= 2019
    if era == "classics":
        return 0 < year <= 2009
    return True


def _mood_score(movie: dict, mood: str, genre: str) -> int:
    mood_terms = set(MOOD_KEYWORDS.get(mood, "").split())
    text = f"{movie.get('genre', '')} {movie.get('overview', '')}".lower()
    score = sum(1 for t in mood_terms if t in text)
    if genre != "Any" and genre.lower() in (movie.get("genre") or "").lower():
        score += 3
    return score


@app.get("/")
def login_page():
    if "user_id" in session:
        return redirect(url_for("admin_dashboard" if session.get("role") == "admin" else "user_dashboard"))
    return render_template("login.html")


@app.get("/dashboard")
@login_required
def user_dashboard():
    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))
    return render_template("index.html", username=session.get("username"))


@app.get("/admin")
@admin_required
def admin_dashboard():
    return render_template("admin.html", username=session.get("username"))


@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_page"))


@app.post("/api/register")
def api_register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip().lower()
    password = (data.get("password") or "").strip()

    if len(username) < 3 or len(password) < 4:
        return jsonify({"error": "Username (min 3 chars) and password (min 4 chars) are required."}), 400

    user = create_user(username, generate_password_hash(password), role="user")
    if not user:
        return jsonify({"error": "Username already exists. Please log in instead."}), 409

    session["user_id"] = user["id"]
    session["username"] = user["username"]
    session["role"] = user["role"]
    return jsonify({"redirect": url_for("user_dashboard")}), 201


@app.post("/api/login")
def api_login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip().lower()
    password = (data.get("password") or "").strip()

    user = get_user_by_username(username)
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid username or password."}), 401

    session["user_id"] = user["id"]
    session["username"] = user["username"]
    session["role"] = user["role"]
    dest = "admin_dashboard" if user["role"] == "admin" else "user_dashboard"
    return jsonify({"redirect": url_for(dest)})


@app.get("/api/quiz")
@login_required
def api_get_quiz():
    quiz = get_user_quiz(session["user_id"])
    return jsonify({"quiz": quiz})


@app.post("/api/quiz/recommendations")
@login_required
def api_quiz_recommendations():
    data = request.get_json(silent=True) or {}
    quiz = {
        "mood": (data.get("mood") or "mind_bending").strip(),
        "genre": (data.get("genre") or "Any").strip(),
        "language": (data.get("language") or "Any").strip(),
        "era": (data.get("era") or "any").strip(),
        "min_rating": float(data.get("min_rating") or 6.5),
    }
    page = max(1, int(data.get("page") or 1))
    save_user_quiz(session["user_id"], quiz)

    try:
        result = discover_movies(
            mood=quiz["mood"],
            genre=quiz["genre"],
            language=quiz["language"],
            era=quiz["era"],
            min_rating=quiz["min_rating"],
            page=page,
        )
    except Exception:
        result = {"source": "local_fallback", "movies": []}

    if result["source"] == "tmdb" and result["movies"]:
        return jsonify({**result, "quiz": quiz, "exact_match": True, "note": ""})

    local = fetch_all_movies(session["user_id"])
    per_page = 12

    exact = [
        m for m in local
        if (quiz["language"] == "Any" or m["language"].lower() == quiz["language"].lower())
        and (quiz["genre"] == "Any" or quiz["genre"].lower() in m["genre"].lower())
        and _in_era(int(m.get("year") or 0), quiz["era"])
        and float(m.get("imdb_rating") or 0) >= quiz["min_rating"]
    ]

    if exact:
        exact.sort(
            key=lambda m: (
                _mood_score(m, quiz["mood"], quiz["genre"]),
                float(m.get("imdb_rating") or 0),
            ),
            reverse=True,
        )
        total_pages = max(1, (len(exact) + per_page - 1) // per_page)
        safe_page = min(page, total_pages)
        start = (safe_page - 1) * per_page
        return jsonify({
            "source": "catalog",
            "quiz": quiz,
            "page": safe_page,
            "total_pages": total_pages,
            "exact_match": True,
            "note": f"Exact catalog match ({len(exact)} titles).",
            "movies": exact[start:start + per_page],
        })

    lang_matches = (
        [m for m in local if m["language"].lower() == quiz["language"].lower()]
        if quiz["language"] != "Any" else []
    )
    if lang_matches:
        lang_matches.sort(
            key=lambda m: (
                _mood_score(m, quiz["mood"], quiz["genre"]),
                float(m.get("imdb_rating") or 0),
            ),
            reverse=True,
        )
        total_pages = max(1, (len(lang_matches) + per_page - 1) // per_page)
        safe_page = min(page, total_pages)
        start = (safe_page - 1) * per_page
        return jsonify({
            "source": "catalog",
            "quiz": quiz,
            "page": safe_page,
            "total_pages": total_pages,
            "exact_match": False,
            "note": (
                f"No exact {quiz['genre']} {quiz['era']} {quiz['min_rating']}+ match for "
                f"{quiz['language']} — showing closest {quiz['language']} picks."
            ),
            "movies": lang_matches[start:start + per_page],
        })

    scored = sorted(
        local,
        key=lambda m: (
            _mood_score(m, quiz["mood"], quiz["genre"]),
            float(m.get("imdb_rating") or 0),
        ),
        reverse=True,
    )
    top_scored = scored[:36]
    total_pages = max(1, (len(top_scored) + per_page - 1) // per_page)
    safe_page = min(page, total_pages)
    start = (safe_page - 1) * per_page

    return jsonify({
        "source": "catalog",
        "quiz": quiz,
        "page": safe_page,
        "total_pages": total_pages,
        "exact_match": False,
        "note": f"No {quiz['language']} titles available yet — showing closest mood/genre picks.",
        "movies": top_scored[start:start + per_page],
    })


@app.get("/api/movies")
@login_required
def get_movies():
    return jsonify({"movies": fetch_all_movies(session["user_id"])})


@app.get("/api/recommendations/<int:movie_id>")
@login_required
def get_recommendations(movie_id: int):
    movies = fetch_all_movies(session["user_id"])
    recs = recommend_movies(movies, movie_id, top_n=6)
    return jsonify({"movie_id": movie_id, "recommendations": recs})


@app.get("/api/for-you")
@login_required
def get_for_you():
    movies = fetch_all_movies(session["user_id"])
    recs = recommend_for_user(movies, top_n=6)
    return jsonify({"recommendations": recs})


@app.post("/api/ratings")
@login_required
def post_rating():
    data = request.get_json(silent=True) or {}
    movie_id = data.get("movie_id")
    rating = data.get("rating")

    if not isinstance(movie_id, int) or not isinstance(rating, (int, float)):
        return jsonify({"error": "movie_id (int) and rating (number) are required"}), 400
    if not (1 <= rating <= 5):
        return jsonify({"error": "rating must be between 1 and 5"}), 400

    add_rating(session["user_id"], movie_id, float(rating))
    movies = fetch_all_movies(session["user_id"])
    return jsonify({
        "status": "saved",
        "movies": movies,
        "for_you": recommend_for_user(movies, top_n=6),
    }), 201


@app.get("/api/admin/overview")
@admin_required
def admin_overview():
    movies = fetch_all_movies()
    users = fetch_all_users()
    total_ratings = sum(u["ratings_given"] for u in users)
    return jsonify({"movies": movies, "users": users, "total_ratings": total_ratings})


@app.post("/api/admin/movies")
@admin_required
def admin_add_movie():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    genre = (data.get("genre") or "").strip()
    overview = (data.get("overview") or "").strip()
    language = (data.get("language") or "English").strip()
    director = (data.get("director") or "Unknown").strip()
    try:
        year = int(data.get("year"))
        imdb_rating = float(data.get("imdb_rating"))
    except (TypeError, ValueError):
        return jsonify({"error": "Year must be an integer and IMDb rating must be a number."}), 400

    if not title or not genre or not overview:
        return jsonify({"error": "All fields are required."}), 400

    ok = add_movie(title, genre, year, imdb_rating, overview, language, director)
    if not ok:
        return jsonify({"error": "A movie with that title already exists."}), 409

    return jsonify({"status": "created", "movies": fetch_all_movies()}), 201


@app.delete("/api/admin/movies/<int:movie_id>")
@admin_required
def admin_delete_movie(movie_id: int):
    delete_movie(movie_id)
    return jsonify({"status": "deleted", "movies": fetch_all_movies()})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)