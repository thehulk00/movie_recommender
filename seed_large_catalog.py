import random
from db import add_movie, init_db

BASE_TITLES = {
    "English": [
        ("Nightfall Protocol", "Sci-Fi Thriller", "Elena Vance"),
        ("Glass Harbor", "Drama Mystery", "Marcus Reid"),
        ("Iron Horizon", "Action Sci-Fi", "Devon Brooks"),
        ("Velvet Static", "Horror Thriller", "Clara Shaw"),
        ("Sunday at Meridian", "Comedy Romance", "Hannah Cole"),
        ("Last Train to Oslo", "Crime Drama", "Owen Grant"),
        ("Echoes of Kepler", "Sci-Fi Adventure", "Nadia Lin"),
        ("Paper Crown", "Biography Drama", "Arthur Penn"),
        ("Midnight Arcade", "Animation Comedy", "Toby Park"),
        ("Redline Convoy", "Action Thriller", "Victor Hale"),
    ],
    "Hindi": [
        ("Raat Ki Parchhai", "Horror Thriller", "Vikramaditya Joshi"),
        ("Chai Aur Chaand", "Comedy Romance", "Neha Kulkarni"),
        ("Dilli Express", "Action Drama", "Rohan Deshmukh"),
        ("Aaina Mahal", "Mystery Drama", "Kavita Nair"),
        ("Gali Number 9", "Comedy Drama", "Sandeep Verma"),
        ("Kohra Junction", "Horror Mystery", "Ananya Sen"),
        ("Surya Vahini", "Action Thriller", "Kabir Mehta"),
        ("Mitti Ke Rang", "Biography Drama", "Meera Iyer"),
        ("Patangbaaz", "Drama Family", "Devansh Rao"),
        ("Bazaar Blues", "Crime Thriller", "Farhan Qureshi"),
    ],
    "Marathi": [
        ("Wada Chirebandi Nights", "Drama Family", "Prashant Patwardhan"),
        ("Sahyadri Ghost", "Horror Mystery", "Amol Joshi"),
        ("Kolhapur Drift", "Action Drama", "Swapnil Sawant"),
        ("Puneri Misal Club", "Comedy Drama", "Chinmay Gokhale"),
        ("Chandani Raat", "Romance Drama", "Tejaswini Pandit"),
        ("Raigad Chronicles", "Action History", "Digpal Patil"),
        ("Bhoot Bangla 1998", "Horror Comedy", "Kedar Shinde"),
        ("Konkan Express", "Adventure Drama", "Mangesh Jadhav"),
        ("Aboli Diaries", "Mystery Thriller", "Priya Bapat"),
        ("Shikshanachi Goshta 2", "Comedy Drama", "Sachin More"),
    ],
    "Korean": [
        ("Seoul Fog", "Thriller Mystery", "Park Jin-woo"),
        ("Han River Signal", "Sci-Fi Thriller", "Kim Soo-min"),
        ("Cafe Midnight", "Romance Comedy", "Lee Ji-eun"),
        ("Neon Dockyard", "Action Crime", "Choi Hyun"),
    ],
    "Japanese": [
        ("Shibuya Loop", "Sci-Fi Mystery", "Haruto Sato"),
        ("Lantern Alley", "Animation Fantasy", "Kenji Takahashi"),
        ("Kyoto Rain", "Drama Romance", "Aoi Watanabe"),
        ("Mecha Vanguard", "Animation Action", "Ren Mori"),
    ],
    "Telugu": [
        ("Godavari Storm", "Action Drama", "Ravi Teja Rao"),
        ("Deccan Vault", "Thriller Crime", "Karthik Varma"),
        ("Temple of Ash", "Horror Fantasy", "Srinivas Reddy"),
        ("Monsoon Melodies", "Comedy Romance", "Harsha Vardhan"),
    ],
    "Tamil": [
        ("Marina Noir", "Crime Thriller", "Aravind Krishnan"),
        (" Madurai Sparks", "Action Drama", "Vetrivel Murugan"),
        ("Clocktower Ghost", "Horror Mystery", "Karthik Subbu"),
        ("Chennai Sketchbook", "Comedy Drama", "Nithya Menon"),
    ],
}

MOOD_TEMPLATES = {
    "Horror": "A chilling supernatural investigation unfolds with eerie soundscapes, dread, and survival twists.",
    "Comedy": "A witty ensemble gets tangled in escalating misunderstandings, sharp banter, and crowd-pleasing chaos.",
    "Sci-Fi": "An experimental breakthrough bends time and memory while testing human loyalty.",
    "Action": "High-stakes pursuits, tactical showdowns, and relentless pacing across a ticking clock.",
    "Thriller": "Every clue flips the suspect list as a quiet cover-up unravels.",
    "Drama": "An intimate character study about sacrifice, ambition, and second chances.",
    "Romance": "Two guarded strangers cross paths repeatedly until timing forces an honest choice.",
    "Animation": "Handcrafted visuals and bold world-building carry an emotional fable for all ages.",
}


def seed_large_library(target_count: int = 280) -> int:
    init_db()
    rng = random.Random(2026)
    added = 0
    years = list(range(1985, 2026))

    for lang, items in BASE_TITLES.items():
        for base_title, genre, director in items:
            for suffix in ("", " II", " Returns", " Archives", " Zero"):
                if added >= target_count:
                    return added
                year = rng.choice(years)
                title = f"{base_title}{suffix} ({year})"
                primary_genre = genre.split()[0]
                overview = MOOD_TEMPLATES.get(
                    primary_genre,
                    "A gripping story of ambition, secrets, and survival.",
                )
                rating = round(rng.uniform(6.2, 9.1), 1)
                if add_movie(title, genre, year, rating, overview, lang, director):
                    added += 1
    return added


if __name__ == "__main__":
    inserted = seed_large_library(280)
    print(f"Inserted {inserted} new movies into movies.db")