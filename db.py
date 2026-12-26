import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash

DB_PATH = Path(__file__).resolve().parent / "movies.db"

# (title, genre, year, imdb_rating, language, director, overview)
SEED_MOVIES = [
    ("Inception", "Sci-Fi Thriller Action", 2010, 8.8, "English", "Christopher Nolan", "A thief who steals corporate secrets through dream-sharing technology is given the inverse task of planting an idea."),
    ("Interstellar", "Sci-Fi Drama Adventure", 2014, 8.7, "English", "Christopher Nolan", "A team of explorers travel through a wormhole in space in an attempt to ensure humanity's survival."),
    ("The Dark Knight", "Action Crime Drama", 2008, 9.0, "English", "Christopher Nolan", "Batman faces his greatest psychological and physical tests when the Joker wreaks havoc on Gotham."),
    ("Tenet", "Sci-Fi Action Thriller", 2020, 7.3, "English", "Christopher Nolan", "Armed with only one word, a secret agent fights for the survival of the entire world through time inversion."),
    ("Oppenheimer", "Biography Drama History", 2023, 8.3, "English", "Christopher Nolan", "The story of American scientist J. Robert Oppenheimer and his role in the development of the atomic bomb."),
    ("Dune: Part One", "Sci-Fi Adventure Drama", 2021, 8.0, "English", "Denis Villeneuve", "Paul Atreides arrives on the dangerous desert planet Arrakis to protect the most valuable element in the galaxy."),
    ("Dune: Part Two", "Sci-Fi Adventure Action", 2024, 8.5, "English", "Denis Villeneuve", "Paul Atreides unites with Chani and the Fremen while seeking revenge against the conspirators who destroyed his family."),
    ("Arrival", "Sci-Fi Mystery Drama", 2016, 7.9, "English", "Denis Villeneuve", "A linguist works with the military to communicate with alien lifeforms after twelve mysterious spacecraft appear."),
    ("Blade Runner 2049", "Sci-Fi Mystery Thriller", 2017, 8.0, "English", "Denis Villeneuve", "Young Blade Runner K's discovery of a long-buried secret leads him to track down former Blade Runner Rick Deckard."),
    ("The Matrix", "Sci-Fi Action", 1999, 8.7, "English", "Lana Wachowski", "A computer hacker learns from mysterious rebels about the true nature of his reality and his role in the war against its controllers."),
    ("Mad Max: Fury Road", "Action Sci-Fi Adventure", 2015, 8.1, "English", "George Miller", "In a post-apocalyptic wasteland, a woman rebels against a tyrannical ruler in search of her homeland."),
    ("Edge of Tomorrow", "Sci-Fi Action", 2014, 7.9, "English", "Doug Liman", "A soldier fighting aliens gets to relive the same day over and over again, the day restarting every time he dies."),
    ("The Martian", "Sci-Fi Adventure Drama", 2015, 8.0, "English", "Ridley Scott", "An astronaut becomes stranded on Mars after his team assumes him dead, and must rely on his ingenuity to survive."),
    ("Gravity", "Sci-Fi Thriller Drama", 2013, 7.7, "English", "Alfonso Cuaron", "Two astronauts work together to survive after an accident leaves them stranded in space."),
    ("Ex Machina", "Sci-Fi Drama Thriller", 2014, 7.7, "English", "Alex Garland", "A young programmer is selected to participate in a ground-breaking experiment in synthetic intelligence."),
    ("Parasite", "Thriller Drama Comedy", 2019, 8.5, "Korean", "Bong Joon-ho", "Greed and class discrimination threaten the newly formed symbiotic relationship between the wealthy Park family and the destitute Kim clan."),
    ("Knives Out", "Mystery Comedy Crime", 2019, 7.9, "English", "Rian Johnson", "A detective investigates the death of the patriarch of an eccentric, combative family."),
    ("Glass Onion", "Mystery Comedy Crime", 2022, 7.1, "English", "Rian Johnson", "Tech billionaire Miles Bron invites his friends for a getaway on his private Greek island, where someone turns up dead."),
    ("Shutter Island", "Mystery Thriller", 2010, 8.2, "English", "Martin Scorsese", "Two US marshals are sent to a mental institution on an inhospitable island in order to investigate the disappearance of a patient."),
    ("Se7en", "Crime Drama Mystery", 1995, 8.6, "English", "David Fincher", "Two detectives, a rookie and a veteran, hunt a serial killer who uses the seven deadly sins as his motives."),
    ("Gone Girl", "Drama Mystery Thriller", 2014, 8.1, "English", "David Fincher", "With his wife's disappearance having become the focus of an intense media circus, a man sees the spotlight turned on him."),
    ("Zodiac", "Crime Drama Mystery", 2007, 7.7, "English", "David Fincher", "A San Francisco cartoonist becomes an amateur detective obsessed with tracking down the Zodiac Killer."),
    ("John Wick", "Action Crime Thriller", 2014, 7.4, "English", "Chad Stahelski", "An ex-hit-man comes out of retirement to track down the gangsters that killed his dog and took everything from him."),
    ("Top Gun: Maverick", "Action Drama", 2022, 8.2, "English", "Joseph Kosinski", "After thirty years, Maverick is still pushing the envelope as a top naval aviator, training a detachment of graduates."),
    ("Mission: Impossible - Fallout", "Action Adventure Thriller", 2018, 7.7, "English", "Christopher McQuarrie", "Ethan Hunt and his IMF team race against time after a mission goes wrong."),
    ("Gladiator", "Action Adventure Drama", 2000, 8.5, "English", "Ridley Scott", "A former Roman General sets out to exact vengeance against the corrupt emperor who murdered his family."),
    ("The Shawshank Redemption", "Drama", 1994, 9.3, "English", "Frank Darabont", "Over the course of several years, two convicts form a friendship, seeking consolation and eventual redemption."),
    ("Whiplash", "Drama Music", 2014, 8.5, "English", "Damien Chazelle", "A promising young drummer enrolls at a cut-throat music conservatory where his dreams of greatness are mentored by an abusive instructor."),
    ("La La Land", "Comedy Drama Music Romance", 2016, 8.0, "English", "Damien Chazelle", "While navigating their careers in Los Angeles, a pianist and an actress fall in love while attempting to reconcile their aspirations."),
    ("The Prestige", "Drama Mystery Sci-Fi", 2006, 8.5, "English", "Christopher Nolan", "After a tragic accident, two stage magicians in 1890s London engage in a battle to create the ultimate illusion."),
    ("Spider-Man: Into the Spider-Verse", "Animation Action Adventure", 2018, 8.4, "English", "Bob Persichetti", "Teen Miles Morales becomes the Spider-Man of his universe and must join with five spider-powered individuals from other dimensions."),
    ("Spider-Man: Across the Spider-Verse", "Animation Action Adventure", 2023, 8.6, "English", "Joaquim Dos Santos", "Miles Morales catapults across the Multiverse, where he encounters a team of Spider-People charged with protecting its very existence."),
    ("Your Name", "Animation Drama Fantasy Romance", 2016, 8.4, "Japanese", "Makoto Shinkai", "Two teenagers share a profound, magical connection upon discovering they are swapping bodies."),
    ("Spirited Away", "Animation Adventure Family", 2001, 8.6, "Japanese", "Hayao Miyazaki", "During her family's move to the suburbs, a sullen 10-year-old girl wanders into a world ruled by gods, witches, and spirits."),
    ("Avengers: Endgame", "Action Adventure Sci-Fi", 2019, 8.4, "English", "Anthony Russo", "After the devastating events of Infinity War, the Avengers assemble once more to reverse Thanos' actions."),
    ("The Wolf of Wall Street", "Biography Comedy Crime", 2013, 8.2, "English", "Martin Scorsese", "Based on the true story of Jordan Belfort, from his rise to a wealthy stock-broker living the high life to his fall."),
    ("3 Idiots", "Comedy Drama", 2009, 8.4, "Hindi", "Rajkumar Hirani", "Two friends are searching for their long lost companion. They revisit their college days and recall the memories of their friend."),
    ("PK", "Comedy Drama Sci-Fi", 2014, 8.1, "Hindi", "Rajkumar Hirani", "An alien on Earth loses the only device he can use to communicate with his spaceship and questions human dogmas."),
    ("Dangal", "Action Biography Drama", 2016, 8.3, "Hindi", "Nitesh Tiwari", "Former wrestler Mahavir Singh Phogat trains his daughters Geeta and Babita to become India's first world-class female wrestlers."),
    ("Andhadhun", "Crime Mystery Thriller", 2018, 8.2, "Hindi", "Sriram Raghavan", "A series of mysterious events change the life of a blind pianist who now must report a crime that was actually never witnessed by him."),
    ("Drishyam", "Crime Drama Mystery Thriller", 2015, 8.2, "Hindi", "Nishikant Kamat", "Desperate measures are taken by a man who tries to save his family from the dark side of the law after they commit an unexpected crime."),
    ("Zindagi Na Milegi Dobara", "Comedy Drama Romance", 2011, 8.2, "Hindi", "Zoya Akhtar", "Three friends decide to turn their fantasy vacation into reality after one of their friends gets engaged."),
    ("12th Fail", "Biography Drama", 2023, 8.8, "Hindi", "Vidhu Vinod Chopra", "The real-life story of IPS Officer Manoj Kumar Sharma and IRS Officer Shraddha Joshi overcoming extreme poverty to pass UPSC."),
    ("Tumbbad", "Drama Fantasy Horror Thriller", 2018, 8.2, "Hindi", "Rahi Anil Barve", "A mythological story about a goddess who created the entire universe and a family's obsession with a cursed treasure."),
    ("RRR", "Action Drama History", 2022, 7.8, "Telugu", "S. S. Rajamouli", "A fearless revolutionary and an officer in the British force, who once shared a deep bond, decide to join forces against the Empire."),
]


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('admin', 'user')) DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS movies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL UNIQUE,
                genre TEXT NOT NULL,
                year INTEGER NOT NULL,
                imdb_rating REAL NOT NULL,
                language TEXT NOT NULL DEFAULT 'English',
                director TEXT NOT NULL DEFAULT 'Unknown',
                overview TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS user_ratings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                movie_id INTEGER NOT NULL,
                rating REAL NOT NULL CHECK (rating >= 1 AND rating <= 5),
                rated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, movie_id),
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
                FOREIGN KEY (movie_id) REFERENCES movies (id) ON DELETE CASCADE
            )
            """
        )

        admin_exists = conn.execute(
            "SELECT id FROM users WHERE username = ?", ("admin",)
        ).fetchone()
        if not admin_exists:
            conn.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                ("admin", generate_password_hash("admin123"), "admin"),
            )

        count = conn.execute("SELECT COUNT(*) AS cnt FROM movies").fetchone()["cnt"]
        if count == 0:
            conn.executemany(
                """
                INSERT INTO movies (title, genre, year, imdb_rating, language, director, overview)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                SEED_MOVIES,
            )
        conn.commit()


def create_user(username: str, password_hash: str, role: str = "user") -> dict | None:
    try:
        with get_connection() as conn:
            cur = conn.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (username, password_hash, role),
            )
            conn.commit()
            return {"id": cur.lastrowid, "username": username, "role": role}
    except sqlite3.IntegrityError:
        return None


def get_user_by_username(username: str) -> dict | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, username, password_hash, role FROM users WHERE username = ?",
            (username,),
        ).fetchone()
    return dict(row) if row else None


def fetch_all_movies(current_user_id: int | None = None) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                m.id,
                m.title,
                m.genre,
                m.year,
                m.imdb_rating,
                m.language,
                m.director,
                m.overview,
                ROUND(AVG(r.rating), 1) AS user_avg_rating,
                COUNT(r.id) AS rating_count,
                MAX(CASE WHEN r.user_id = ? THEN r.rating ELSE NULL END) AS my_rating
            FROM movies m
            LEFT JOIN user_ratings r ON r.movie_id = m.id
            GROUP BY m.id
            ORDER BY m.imdb_rating DESC, m.id ASC
            """,
            (current_user_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def add_rating(user_id: int, movie_id: int, rating: float) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO user_ratings (user_id, movie_id, rating)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, movie_id)
            DO UPDATE SET rating = excluded.rating, rated_at = CURRENT_TIMESTAMP
            """,
            (user_id, movie_id, rating),
        )
        conn.commit()


def add_movie(
    title: str,
    genre: str,
    year: int,
    imdb_rating: float,
    overview: str,
    language: str = "English",
    director: str = "Unknown",
) -> bool:
    try:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO movies (title, genre, year, imdb_rating, language, director, overview)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (title, genre, year, imdb_rating, language, director, overview),
            )
            conn.commit()
            return True
    except sqlite3.IntegrityError:
        return False


def delete_movie(movie_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM movies WHERE id = ?", (movie_id,))
        conn.commit()


def fetch_all_users() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT u.id, u.username, u.role, u.created_at, COUNT(r.id) AS ratings_given
            FROM users u
            LEFT JOIN user_ratings r ON r.user_id = u.id
            GROUP BY u.id
            ORDER BY u.id ASC
            """
        ).fetchall()
    return [dict(row) for row in rows]
def save_user_quiz(user_id: int, quiz: dict) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS user_quiz (
                user_id INTEGER PRIMARY KEY,
                mood TEXT NOT NULL,
                genre TEXT NOT NULL,
                language TEXT NOT NULL,
                era TEXT NOT NULL,
                min_rating REAL NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
            """
        )
        conn.execute(
            """
            INSERT INTO user_quiz (user_id, mood, genre, language, era, min_rating)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                mood = excluded.mood,
                genre = excluded.genre,
                language = excluded.language,
                era = excluded.era,
                min_rating = excluded.min_rating,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                user_id,
                quiz["mood"],
                quiz["genre"],
                quiz["language"],
                quiz["era"],
                quiz["min_rating"],
            ),
        )
        conn.commit()


def get_user_quiz(user_id: int) -> dict | None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS user_quiz (
                user_id INTEGER PRIMARY KEY,
                mood TEXT NOT NULL,
                genre TEXT NOT NULL,
                language TEXT NOT NULL,
                era TEXT NOT NULL,
                min_rating REAL NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        row = conn.execute(
            "SELECT mood, genre, language, era, min_rating FROM user_quiz WHERE user_id = ?",
            (user_id,),
        ).fetchone()
    return dict(row) if row else None