import sys
import json
import hashlib
import os
import math
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QStackedWidget,
    QMessageBox, QScrollArea, QFrame, QTabWidget,
    QComboBox, QGridLayout, QProgressBar
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont

USERS_FILE = 'users.json'
MOVIES_FILE = 'movies.json'


# ==========================================
# 1. GESTIUNEA UTILIZATORILOR
# ==========================================

def load_users():
    if not os.path.exists(USERS_FILE):
        return {}

    with open(USERS_FILE, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


def save_users(users):
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, indent=4, ensure_ascii=False)


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def create_user(username, password):
    users = load_users()

    if username in users:
        return False

    users[username] = {
        "password": hash_password(password),
        "favorites": [],
        "unfavorites": []
    }

    save_users(users)
    return True


def verify_user(username, password):
    users = load_users()

    if username in users and users[username]["password"] == hash_password(password):
        return username

    return None


def get_user_preferences(username):
    users = load_users()

    if username in users:
        return (
            users[username].get("favorites", []),
            users[username].get("unfavorites", [])
        )

    return [], []


def add_preference(username, movie_id, status):
    users = load_users()

    if username in users:

        if movie_id in users[username].get("favorites", []):
            users[username]["favorites"].remove(movie_id)

        if movie_id in users[username].get("unfavorites", []):
            users[username]["unfavorites"].remove(movie_id)

        if status == 'favorite':
            users[username].setdefault("favorites", []).append(movie_id)

        elif status == 'unfavorite':
            users[username].setdefault("unfavorites", []).append(movie_id)

        save_users(users)


# ==========================================
# 2. CATALOGUL DE FILME
# ==========================================

def load_movies():

    existing_movies = []

    if os.path.exists(MOVIES_FILE):
        with open(MOVIES_FILE, 'r', encoding='utf-8') as f:
            try:
                existing_movies = json.load(f)
            except:
                pass

    if len(existing_movies) > 100:
        return existing_movies

    raw_movie_data = [

        # ACȚIUNE ȘI AVENTURĂ
        ("The Dark Knight", "Acțiune", 2008),
        ("Inception", "Acțiune", 2010),
        ("The Matrix", "Acțiune", 1999),
        ("Gladiator", "Acțiune", 2000),
        ("Mad Max: Fury Road", "Acțiune", 2015),
        ("John Wick", "Acțiune", 2014),
        ("Die Hard", "Acțiune", 1988),
        ("Terminator 2: Judgment Day", "Acțiune", 1991),
        ("Avengers: Endgame", "Acțiune", 2019),
        ("Jurassic Park", "Aventură", 1993),
        ("Indiana Jones and the Raiders of the Lost Ark", "Aventură", 1981),
        ("Pirates of the Caribbean: The Curse of the Black Pearl", "Aventură", 2003),
        ("Back to the Future", "Aventură", 1985),
        ("The Lord of the Rings: The Fellowship of the Ring", "Aventură", 2001),
        ("The Lord of the Rings: The Two Towers", "Aventură", 2002),
        ("The Lord of the Rings: The Return of the King", "Aventură", 2003),
        ("Spider-Man: No Way Home", "Acțiune", 2021),
        ("Léon: The Professional", "Acțiune", 1994),
        ("V for Vendetta", "Acțiune", 2005),
        ("Kill Bill: Vol. 1", "Acțiune", 2003),
        ("Kill Bill: Vol. 2", "Acțiune", 2004),
        ("Casino Royale", "Acțiune", 2006),
        ("Mission: Impossible - Fallout", "Acțiune", 2018),
        ("Logan", "Acțiune", 2017),
        ("Batman Begins", "Acțiune", 2005),
        ("The Dark Knight Rises", "Acțiune", 2012),
        ("Gladiator II", "Acțiune", 2024),
        ("Top Gun: Maverick", "Acțiune", 2022),
        ("Dune: Part Two", "Aventură", 2024),

        # SCIENCE FICTION ȘI FANTASY
        ("Interstellar", "Science-Fiction", 2014),
        ("Avatar", "Science-Fiction", 2009),
        ("Blade Runner 2049", "Science-Fiction", 2017),
        ("Dune", "Science-Fiction", 2021),
        ("Alien", "Science-Fiction", 1979),
        ("Aliens", "Science-Fiction", 1986),
        ("The Terminator", "Science-Fiction", 1984),
        ("Arrival", "Science-Fiction", 2016),
        ("The Martian", "Science-Fiction", 2015),
        ("Ex Machina", "Science-Fiction", 2014),
        ("Star Wars: Episode IV - A New Hope", "Science-Fiction", 1977),
        ("Star Wars: Episode V - The Empire Strikes Back", "Science-Fiction", 1980),
        ("Gravity", "Science-Fiction", 2013),
        ("Harry Potter and the Sorcerer's Stone", "Fantasy", 2001),
        ("Harry Potter and the Deathly Hallows: Part 2", "Fantasy", 2011),
        ("Pan's Labyrinth", "Fantasy", 2006),
        ("The Hobbit: An Unexpected Journey", "Fantasy", 2012),
        ("Avatar: The Way of Water", "Science-Fiction", 2022),

        # DRAMĂ
        ("The Shawshank Redemption", "Dramă", 1994),
        ("Forrest Gump", "Dramă", 1994),
        ("Fight Club", "Dramă", 1999),
        ("The Godfather", "Dramă", 1972),
        ("The Godfather: Part II", "Dramă", 1974),
        ("Schindler's List", "Dramă", 1993),
        ("Joker", "Dramă", 2019),
        ("The Green Mile", "Dramă", 1999),
        ("12 Angry Men", "Dramă", 1957),
        ("Good Will Hunting", "Dramă", 1997),
        ("Requiem for a Dream", "Dramă", 2000),
        ("American Beauty", "Dramă", 1999),
        ("A Beautiful Mind", "Dramă", 2001),
        ("The Pursuit of Happyness", "Dramă", 2006),
        ("There Will Be Blood", "Dramă", 2007),
        ("No Country for Old Men", "Dramă", 2007),
        ("Gran Torino", "Dramă", 2008),
        ("Dead Poets Society", "Dramă", 1989),
        ("Catch Me If You Can", "Dramă", 2002),
        ("The Truman Show", "Dramă", 1998),
        ("Rocky", "Dramă", 1976),
        ("Braveheart", "Dramă", 1995),
        ("Million Dollar Baby", "Dramă", 2004),
        ("Slumdog Millionaire", "Dramă", 2008),
        ("Whiplash", "Dramă", 2014),
        ("The Departed", "Dramă", 2006),

        # THRILLER, MISTER ȘI CRIMĂ
        ("Pulp Fiction", "Crimă", 1994),
        ("Se7en", "Thriller", 1995),
        ("The Silence of the Lambs", "Thriller", 1991),
        ("The Prestige", "Mister", 2006),
        ("Shutter Island", "Mister", 2010),
        ("Gone Girl", "Mister", 2014),
        ("Knives Out", "Mister", 2019),
        ("Parasite", "Thriller", 2019),
        ("Prisoners", "Thriller", 2013),
        ("Zodiac", "Mister", 2007),
        ("Goodfellas", "Crimă", 1990),
        ("The Usual Suspects", "Mister", 1995),
        ("Memento", "Mister", 2000),
        ("Scarface", "Crimă", 1983),
        ("Reservoir Dogs", "Crimă", 1992),
        ("Fargo", "Crimă", 1996),
        ("Nightcrawler", "Thriller", 2014),
        ("Snatch", "Crimă", 2000),
        ("Heat", "Crimă", 1995),
        ("L.A. Confidential", "Mister", 1997),
        ("Sicario", "Thriller", 2015),
        ("The Sixth Sense", "Mister", 1999),
        ("Mystic River", "Mister", 2003),
        ("Glass Onion", "Mister", 2022),

        # HORROR ȘI PSIHOLOGIC
        ("The Shining", "Horror", 1980),
        ("Psycho", "Horror", 1960),
        ("The Conjuring", "Horror", 2013),
        ("The Exorcist", "Horror", 1973),
        ("Halloween", "Horror", 1978),
        ("A Nightmare on Elm Street", "Horror", 1984),
        ("Hereditary", "Horror", 2018),
        ("Get Out", "Psihologic", 2017),
        ("Black Swan", "Psihologic", 2010),
        ("Split", "Psihologic", 2016),
        ("Donnie Darko", "Psihologic", 2001),
        ("A Clockwork Orange", "Psihologic", 1971),
        ("The Thing", "Horror", 1982),
        ("It", "Horror", 2017),
        ("Scream", "Horror", 1996),
        ("Saw", "Horror", 2004),
        ("The Ring", "Horror", 2002),
        ("Sinister", "Horror", 2012),
        ("Midsommar", "Horror", 2019),
        ("The Babadook", "Horror", 2014),
        ("A Quiet Place", "Horror", 2018),

        # COMEDIE ȘI ROMANTIC
        ("The Hangover", "Comedie", 2009),
        ("Superbad", "Comedie", 2007),
        ("Dumb and Dumber", "Comedie", 1994),
        ("Groundhog Day", "Comedie", 1993),
        ("Step Brothers", "Comedie", 2008),
        ("Titanic", "Romantic", 1997),
        ("Pride & Prejudice", "Romantic", 2005),
        ("La La Land", "Romantic", 2016),
        ("The Notebook", "Romantic", 2004),
        ("Casablanca", "Romantic", 1942),
        ("Crazy, Stupid, Love.", "Romantic", 2011),
        ("Silver Linings Playbook", "Romantic", 2012),
        ("500 Days of Summer", "Romantic", 2009),
        ("Amélie", "Romantic", 2001),
        ("Before Sunrise", "Romantic", 1995),
        ("The Grand Budapest Hotel", "Comedie", 2014),
        ("Tropic Thunder", "Comedie", 2008),
        ("Anchorman", "Comedie", 2004),
        ("Borat", "Comedie", 2006),
        ("Shaun of the Dead", "Comedie", 2004),
        ("Hot Fuzz", "Comedie", 2007),

        # ANIMAȚIE
        ("The Lion King", "Animație", 1994),
        ("Spider-Man: Into the Spider-Verse", "Animație", 2018),
        ("Spirited Away", "Animație", 2001),
        ("Toy Story", "Animație", 1995),
        ("WALL-E", "Animație", 2008),
        ("Coco", "Animație", 2017),
        ("Inside Out", "Animație", 2015),
        ("Up", "Animație", 2009),
        ("Finding Nemo", "Animație", 2003),
        ("Shrek", "Animație", 2001),
        ("How to Train Your Dragon", "Animație", 2010),
        ("Ratatouille", "Animație", 2007),
        ("The Incredibles", "Animație", 2004),
        ("Monsters, Inc.", "Animație", 2001),
        ("Princess Mononoke", "Animație", 1997),
        ("My Neighbor Totoro", "Animație", 1988),

        # ISTORIC ȘI BIOGRAFIC
        ("The Wolf of Wall Street", "Biografic", 2013),
        ("Oppenheimer", "Biografic", 2023),
        ("The Social Network", "Biografic", 2010),
        ("Bohemian Rhapsody", "Biografic", 2018),
        ("Hacksaw Ridge", "Istoric", 2016),
        ("1917", "Istoric", 2019),
        ("Dunkirk", "Istoric", 2017),
        ("The Pianist", "Istoric", 2002),
        ("Apollo 13", "Biografic", 1995),
        ("The Imitation Game", "Biografic", 2014),
        ("The Theory of Everything", "Biografic", 2014),
        ("Lincoln", "Istoric", 2012),
        ("The King's Speech", "Istoric", 2010)
    ]

    extended_movies = []

    for i, (title, genre, year) in enumerate(raw_movie_data, start=1):
        extended_movies.append({
            "id": i,
            "title": title,
            "genre": genre,
            "year": year
        })

    with open(MOVIES_FILE, 'w', encoding='utf-8') as f:
        json.dump(extended_movies, f, indent=4, ensure_ascii=False)

    return extended_movies


# ==========================================
# 3. ALGORITMUL DE RECOMANDARE
# ==========================================

def build_interaction_matrix():

    users = load_users()
    movies = load_movies()

    matrix = {}

    for username, data in users.items():

        matrix[username] = {}

        for mid in data.get("favorites", []):
            matrix[username][mid] = 1

        for mid in data.get("unfavorites", []):
            matrix[username][mid] = -1

    return matrix, users, movies


def get_genre_profile(username, users=None, movies=None):

    users = users if users is not None else load_users()
    movies = movies if movies is not None else load_movies()

    user_data = users.get(username, {})
    favorite_ids = set(user_data.get("favorites", []))

    counts = {}

    for movie in movies:
        if movie["id"] in favorite_ids:
            genre = movie["genre"]
            counts[genre] = counts.get(genre, 0) + 1

    total = sum(counts.values())

    if total == 0:
        return {}

    return {
        genre: count / total
        for genre, count in counts.items()
    }


def cosine_similarity_dict(profile_a, profile_b):

    keys = set(profile_a) | set(profile_b)

    if not keys:
        return 0.0

    dot = sum(
        profile_a.get(key, 0.0) * profile_b.get(key, 0.0)
        for key in keys
    )

    norm_a = math.sqrt(sum(
        profile_a.get(key, 0.0) ** 2 for key in keys
    ))

    norm_b = math.sqrt(sum(
        profile_b.get(key, 0.0) ** 2 for key in keys
    ))

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return max(0.0, min(1.0, dot / (norm_a * norm_b)))


def calculate_user_similarity(
    target_user,
    other_user,
    interaction_matrix,
    genre_profiles=None,
    min_corated=1
):
    """Calculează asemănarea dintre doi utilizatori, cu penalizare
    pentru comparațiile bazate pe foarte puține evaluări comune.
    """
    target_ratings = interaction_matrix.get(target_user, {})
    other_ratings = interaction_matrix.get(other_user, {})

    common_ids = set(target_ratings) & set(other_ratings)
    all_ids = set(target_ratings) | set(other_ratings)

    dot = sum(
        target_ratings.get(mid, 0) * other_ratings.get(mid, 0)
        for mid in all_ids
    )
    norm_target = math.sqrt(sum(
        target_ratings.get(mid, 0) ** 2 for mid in all_ids
    ))
    norm_other = math.sqrt(sum(
        other_ratings.get(mid, 0) ** 2 for mid in all_ids
    ))

    item_similarity = (
        dot / (norm_target * norm_other)
        if norm_target and norm_other else 0.0
    )
    item_similarity = max(0.0, min(1.0, item_similarity))

    # O asemănare bazată pe puține filme comune primește o încredere mai mică.
    overlap_confidence = len(common_ids) / (len(common_ids) + 4.0)
    adjusted_item_similarity = item_similarity * overlap_confidence

    genre_profiles = genre_profiles or {}
    genre_similarity = cosine_similarity_dict(
        genre_profiles.get(target_user, {}),
        genre_profiles.get(other_user, {})
    )

    if target_ratings and other_ratings:
        combined = (
            0.60 * adjusted_item_similarity
            + 0.40 * genre_similarity
        )
    else:
        combined = genre_similarity

    common_favorites = sum(
        1 for mid in common_ids
        if target_ratings[mid] == 1 and other_ratings[mid] == 1
    )

    return max(0.0, min(1.0, combined)), len(common_ids), common_favorites


def get_nearest_neighbors(
    target_user,
    interaction_matrix,
    users=None,
    movies=None,
    k=10
):
    users = users if users is not None else load_users()
    movies = movies if movies is not None else load_movies()

    genre_profiles = {
        username: get_genre_profile(username, users, movies)
        for username in users
    }

    neighbors = []

    for other_user in interaction_matrix:
        if other_user == target_user:
            continue

        similarity, common_count, common_favorites = calculate_user_similarity(
            target_user,
            other_user,
            interaction_matrix,
            genre_profiles
        )

        if similarity <= 0:
            continue

        shared_genres = sorted(
            set(genre_profiles.get(target_user, {}))
            & set(genre_profiles.get(other_user, {}))
        )

        neighbors.append({
            "username": other_user,
            "similarity": similarity,
            "corated_count": common_count,
            "common_favs": common_favorites,
            "shared_genres": shared_genres
        })

    neighbors.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )
    return neighbors[:k]


def predict_movie_preference(
    target_user,
    movie_id,
    neighbors,
    interaction_matrix
):
    """Estimare bayesiană: voturile au o valoare inițială neutră,
    astfel încât un singur vot să nu producă automat 100%.
    """
    weighted_likes = 0.0
    weighted_dislikes = 0.0
    positive_users = []
    negative_user_count = 0
    common_favorite_support = 0

    for neighbor in neighbors:
        username = neighbor["username"]
        similarity = neighbor["similarity"]
        rating = interaction_matrix.get(username, {}).get(movie_id, 0)

        if rating == 1:
            weighted_likes += similarity
            positive_users.append(neighbor)
            if neighbor.get("common_favs", 0) > 0:
                common_favorite_support += 1
        elif rating == -1:
            weighted_dislikes += similarity
            negative_user_count += 1

    weighted_evidence = weighted_likes + weighted_dislikes
    prior_strength = 2.5
    neutral_prior = 0.5

    if weighted_evidence == 0:
        collaborative_score = neutral_prior
    else:
        collaborative_score = (
            weighted_likes + prior_strength * neutral_prior
        ) / (weighted_evidence + prior_strength)

    support_score = 1.0 - math.exp(-weighted_evidence / 2.0)

    return {
        "collaborative_score": max(0.0, min(1.0, collaborative_score)),
        "weighted_likes": weighted_likes,
        "weighted_dislikes": weighted_dislikes,
        "weighted_evidence": weighted_evidence,
        "support_score": support_score,
        "positive_users": positive_users,
        "positive_user_count": len(positive_users),
        "negative_user_count": negative_user_count,
        "common_favorite_support": common_favorite_support
    }


def generate_recommendation_explanation(
    pred_data,
    genre_count,
    genre_share,
    total_favorites,
    movie,
    average_favorite_year=None
):
    """Generează motive clare, bazate pe preferințele și evaluările existente."""
    reasons = []
    genre = movie.get("genre", "necunoscut")
    title = movie.get("title", "Acest film")

    if genre_count > 0:
        reasons.append(
            f"Ai apreciat deja {genre_count} "
            f"{'film' if genre_count == 1 else 'filme'} din genul {genre}; "
            f"acesta este tot un film de {genre}."
        )

        if total_favorites > 0:
            reasons.append(
                f"Filmele de {genre} reprezintă "
                f"{genre_share * 100:.0f}% din lista ta de favorite."
            )

    if pred_data and pred_data.get("positive_user_count", 0) > 0:
        count = pred_data["positive_user_count"]
        reasons.append(
            f"{count} "
            f"{'utilizator cu preferințe apropiate l-a apreciat' if count == 1 else 'utilizatori cu preferințe apropiate l-au apreciat'}."
        )

    if pred_data and pred_data.get("common_favorite_support", 0) > 0:
        count = pred_data["common_favorite_support"]
        reasons.append(
            f"{count} "
            f"{'dintre acești utilizatori are' if count == 1 else 'dintre acești utilizatori au'} "
            "și filme favorite în comun cu tine."
        )

    if pred_data and pred_data.get("negative_user_count", 0) > 0:
        count = pred_data["negative_user_count"]
        reasons.append(
            f"De asemenea, {count} "
            f"{'utilizator cu preferințe apropiate nu l-a apreciat' if count == 1 else 'utilizatori cu preferințe apropiate nu l-au apreciat'}; "
            "acest feedback este luat în calcul la ordonarea recomandărilor."
        )

    if average_favorite_year is not None:
        year_distance = abs(
            movie.get("year", average_favorite_year) - average_favorite_year
        )
        if year_distance <= 8:
            reasons.append(
                f"Este lansat în {movie.get('year')}, aproape de perioada "
                "filmelor pe care le-ai adăugat la Favorite."
            )

    if not reasons:
        reasons.append(
            f"{title} a fost selectat deoarece se potrivește genurilor "
            "din profilul tău și este o sugestie nouă din catalog."
        )

    # Păstrăm maximum patru motive clare și distincte.
    return reasons[:4]


def generate_recommendations(target_user, k=10, limit=5):
    interaction_matrix, users, movies = build_interaction_matrix()

    if target_user not in interaction_matrix:
        return [], []

    target_ratings = interaction_matrix[target_user]
    target_profile = get_genre_profile(target_user, users, movies)
    favorite_ids = set(users.get(target_user, {}).get("favorites", []))

    movie_by_id = {movie["id"]: movie for movie in movies}
    favorite_movies = [
        movie_by_id[mid]
        for mid in favorite_ids
        if mid in movie_by_id
    ]
    total_favorites = len(favorite_movies)

    genre_counts = {}
    for favorite_movie in favorite_movies:
        genre = favorite_movie.get("genre", "")
        genre_counts[genre] = genre_counts.get(genre, 0) + 1

    average_favorite_year = None
    if favorite_movies:
        average_favorite_year = sum(
            movie.get("year", 0) for movie in favorite_movies
        ) / len(favorite_movies)

    neighbors = get_nearest_neighbors(
        target_user,
        interaction_matrix,
        users,
        movies,
        k
    )

    recommendations = []
    distinct_genres = max(1, len(set(
        movie.get("genre", "") for movie in movies
    )))

    for movie in movies:
        movie_id = movie["id"]

        # Nu recomandăm filme deja evaluate de utilizator.
        if movie_id in target_ratings:
            continue

        genre = movie.get("genre", "")
        genre_count = genre_counts.get(genre, 0)
        genre_share = (
            genre_count / total_favorites
            if total_favorites else 0.0
        )

        # Netezire bayesiană pentru profilul de genuri.
        # Un număr mic de favorite nu duce la o potrivire artificială de 100%.
        genre_prior = 1.0 / distinct_genres
        genre_score = (
            (genre_count + 2.0 * genre_prior) / (total_favorites + 2.0)
            if total_favorites else genre_prior
        )

        pred_data = predict_movie_preference(
            target_user,
            movie_id,
            neighbors,
            interaction_matrix
        )

        collaborative_score = pred_data["collaborative_score"]
        support_score = pred_data["support_score"]

        # Scor hibrid: profil personal + preferințe colective + cantitatea
        # de dovezi disponibile. Ponderile sunt normalizate și scorul nu
        # poate ajunge artificial la 100%.
        final_score = (
            0.52 * genre_score
            + 0.38 * collaborative_score
            + 0.10 * support_score
        )
        final_score = max(0.0, min(0.97, final_score))

        reasons = generate_recommendation_explanation(
            pred_data,
            genre_count,
            genre_share,
            total_favorites,
            movie,
            average_favorite_year
        )

        recommendations.append({
            "movie": movie,
            "raw_prediction": final_score,
            "stats": pred_data,
            "explanation": reasons
        })

    recommendations.sort(
        key=lambda item: item["raw_prediction"],
        reverse=True
    )

    # Afișăm cel mult cinci recomandări, chiar dacă apelantul cere mai multe.
    return recommendations[:min(limit, 5)], neighbors


# ==========================================
# 4. INTERFAȚA GRAFICĂ
# ==========================================

class MovieApp(QWidget):

    def __init__(self):
        super().__init__()

        self.current_user = None
        self.movie_card_buttons = {}
        self.all_movies_data = []

        self.initUI()

    def initUI(self):

        self.setWindowTitle("Recomandări Filme")
        self.resize(1000, 850)

        self.setStyleSheet(
            "background-color: #1e1e2e; "
            "color: #cdd6f4; "
            "font-family: 'Segoe UI', Arial;"
        )

        self.layout = QVBoxLayout()
        self.stacked_widget = QStackedWidget()

        self.login_widget = self.create_login_ui()
        self.main_widget = self.create_main_ui()

        self.stacked_widget.addWidget(self.login_widget)
        self.stacked_widget.addWidget(self.main_widget)

        self.layout.addWidget(self.stacked_widget)

        self.setLayout(self.layout)

    def create_login_ui(self):

        widget = QWidget()
        layout = QVBoxLayout()

        layout.setAlignment(Qt.AlignCenter)

        title = QLabel("🎬 Autentificare")
        title.setFont(QFont("Segoe UI", 28, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Nume utilizator")

        self.username_input.setStyleSheet(
            "padding: 12px; "
            "border-radius: 6px; "
            "background: #313244; "
            "border: 1px solid #45475a; "
            "font-size: 14px;"
        )

        self.username_input.setFixedWidth(320)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Parolă")
        self.password_input.setEchoMode(QLineEdit.Password)

        self.password_input.setStyleSheet(
            "padding: 12px; "
            "border-radius: 6px; "
            "background: #313244; "
            "border: 1px solid #45475a; "
            "font-size: 14px;"
        )

        self.password_input.setFixedWidth(320)

        login_btn = QPushButton("Intră în cont")
        login_btn.setFixedWidth(320)
        login_btn.setCursor(Qt.PointingHandCursor)

        login_btn.setStyleSheet(
            "padding: 12px; "
            "background-color: #89b4fa; "
            "color: #11111b; "
            "font-weight: bold; "
            "border-radius: 6px; "
            "font-size: 14px;"
        )

        login_btn.clicked.connect(self.handle_login)

        signup_btn = QPushButton("Creează cont")
        signup_btn.setFixedWidth(320)
        signup_btn.setCursor(Qt.PointingHandCursor)

        signup_btn.setStyleSheet(
            "padding: 12px; "
            "background-color: #a6e3a1; "
            "color: #11111b; "
            "font-weight: bold; "
            "border-radius: 6px; "
            "font-size: 14px;"
        )

        signup_btn.clicked.connect(self.handle_signup)

        layout.addWidget(title)
        layout.addSpacing(40)

        layout.addWidget(
            self.username_input,
            alignment=Qt.AlignCenter
        )

        layout.addSpacing(15)

        layout.addWidget(
            self.password_input,
            alignment=Qt.AlignCenter
        )

        layout.addSpacing(25)

        layout.addWidget(
            login_btn,
            alignment=Qt.AlignCenter
        )

        layout.addSpacing(10)

        layout.addWidget(
            signup_btn,
            alignment=Qt.AlignCenter
        )

        widget.setLayout(layout)

        return widget

    def create_main_ui(self):

        widget = QWidget()

        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(15, 15, 15, 15)

        # HEADER
        header_layout = QHBoxLayout()

        self.welcome_label = QLabel("Salut!")
        self.welcome_label.setFont(
            QFont("Segoe UI", 18, QFont.Bold)
        )

        logout_btn = QPushButton("Deconectare")
        logout_btn.setCursor(Qt.PointingHandCursor)

        logout_btn.setStyleSheet(
            "padding: 8px 16px; "
            "background-color: #f38ba8; "
            "color: #11111b; "
            "border-radius: 6px; "
            "font-weight: bold;"
        )

        logout_btn.clicked.connect(self.handle_logout)

        header_layout.addWidget(self.welcome_label)
        header_layout.addStretch()
        header_layout.addWidget(logout_btn)

        self.main_layout.addLayout(header_layout)
        self.main_layout.addSpacing(10)

        # TABURI
        self.tabs = QTabWidget()

        self.tabs.setStyleSheet("""
            QTabBar::tab {
                background: #313244;
                color: #cdd6f4;
                padding: 12px 25px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-weight: bold;
                font-size: 14px;
            }

            QTabBar::tab:selected {
                background: #89b4fa;
                color: #11111b;
            }

            QTabWidget::pane {
                border: 2px solid #45475a;
                border-radius: 6px;
                border-top-left-radius: 0;
                background: #1e1e2e;
            }
        """)

        self.tabs.currentChanged.connect(self.on_tab_changed)

        # TAB 1: CATALOG
        self.tab_catalog = QWidget()
        self.setup_catalog_tab()

        # TAB 2: RECOMANDĂRI
        self.tab_recommendations = QWidget()
        self.setup_recommendations_tab()

        self.tabs.addTab(
            self.tab_catalog,
            "📚 Catalog Filme"
        )

        self.tabs.addTab(
            self.tab_recommendations,
            "✨ Recomandări pentru Tine"
        )

        self.main_layout.addWidget(self.tabs)

        widget.setLayout(self.main_layout)

        return widget

    def setup_catalog_tab(self):

        layout = QVBoxLayout()

        toolbar = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Caută după titlu..."
        )

        self.search_input.setStyleSheet(
            "padding: 8px; "
            "border-radius: 4px; "
            "background: #313244; "
            "border: 1px solid #45475a;"
        )

        self.search_input.textChanged.connect(
            self.filter_catalog
        )

        self.genre_combo = QComboBox()

        self.genre_combo.setStyleSheet(
            "padding: 8px; "
            "border-radius: 4px; "
            "background: #313244; "
            "border: 1px solid #45475a;"
        )

        self.genre_combo.currentIndexChanged.connect(
            self.filter_catalog
        )

        self.sort_combo = QComboBox()

        self.sort_combo.addItems([
            "Implicit",
            "A-Z",
            "Z-A",
            "An (Nou-Vechi)",
            "An (Vechi-Nou)"
        ])

        self.sort_combo.setStyleSheet(
            "padding: 8px; "
            "border-radius: 4px; "
            "background: #313244; "
            "border: 1px solid #45475a;"
        )

        self.sort_combo.currentIndexChanged.connect(
            self.filter_catalog
        )

        self.view_combo = QComboBox()

        self.view_combo.addItems([
            "Toate filmele",
            "Filme Favorite ❤️",
            "Filme Neplăcute 👎",
            "Neevaluate"
        ])

        self.view_combo.setStyleSheet(
            "padding: 8px; "
            "border-radius: 4px; "
            "background: #313244; "
            "border: 1px solid #45475a;"
        )

        self.view_combo.currentIndexChanged.connect(
            self.filter_catalog
        )

        toolbar.addWidget(self.search_input, 2)
        toolbar.addWidget(self.genre_combo, 1)
        toolbar.addWidget(self.sort_combo, 1)
        toolbar.addWidget(self.view_combo, 1)

        layout.addLayout(toolbar)

        self.scroll_catalog = QScrollArea()
        self.scroll_catalog.setWidgetResizable(True)

        self.scroll_catalog.setStyleSheet(
            "border: none; "
            "background-color: transparent;"
        )

        self.catalog_container = QWidget()

        self.catalog_layout = QGridLayout()
        self.catalog_layout.setSpacing(15)
        self.catalog_layout.setAlignment(Qt.AlignTop)

        self.catalog_container.setLayout(
            self.catalog_layout
        )

        self.scroll_catalog.setWidget(
            self.catalog_container
        )

        layout.addWidget(self.scroll_catalog)

        self.tab_catalog.setLayout(layout)

    def setup_recommendations_tab(self):

        layout = QVBoxLayout()

        self.scroll_rec = QScrollArea()
        self.scroll_rec.setWidgetResizable(True)

        self.scroll_rec.setStyleSheet(
            "border: none; "
            "background-color: transparent;"
        )

        self.recs_container = QWidget()

        self.recs_layout = QVBoxLayout()

        self.recs_container.setLayout(
            self.recs_layout
        )

        self.scroll_rec.setWidget(
            self.recs_container
        )

        layout.addWidget(self.scroll_rec)

        self.tab_recommendations.setLayout(layout)

    # ==========================================
    # 5. LOGICA EVENIMENTELOR
    # ==========================================

    def handle_login(self):

        user = self.username_input.text().strip()
        pwd = self.password_input.text().strip()

        if verify_user(user, pwd):

            self.current_user = user

            self.load_initial_data()

            self.stacked_widget.setCurrentIndex(1)

        else:
            QMessageBox.warning(
                self,
                "Eroare",
                "Credențiale incorecte!"
            )

    def handle_signup(self):

        user = self.username_input.text().strip()
        pwd = self.password_input.text().strip()

        if not user or not pwd:

            QMessageBox.warning(
                self,
                "Eroare",
                "Completează toate câmpurile!"
            )

            return

        if create_user(user, pwd):

            QMessageBox.information(
                self,
                "Succes",
                "Cont creat! Acum te poți autentifica."
            )

        else:

            QMessageBox.warning(
                self,
                "Eroare",
                "Numele de utilizator există deja."
            )

    def handle_logout(self):

        self.current_user = None

        self.username_input.clear()
        self.password_input.clear()

        self.stacked_widget.setCurrentIndex(0)

    def load_initial_data(self):

        self.welcome_label.setText(
            f"Salut, {self.current_user}! 🍿"
        )

        self.all_movies_data = load_movies()

        genres = sorted(
            list(set(
                movie["genre"]
                for movie in self.all_movies_data
            ))
        )

        self.genre_combo.blockSignals(True)

        self.genre_combo.clear()
        self.genre_combo.addItem("Toate genurile")
        self.genre_combo.addItems(genres)

        self.genre_combo.blockSignals(False)

        self.filter_catalog()

        self.clear_layout(self.recs_layout)

    def on_tab_changed(self, index):

        if index == 1:
            self.load_recommendations()

    def set_preference(self, movie_id, status):

        add_preference(
            self.current_user,
            movie_id,
            status
        )

        favs, unfavs = get_user_preferences(
            self.current_user
        )

        if movie_id in self.movie_card_buttons:

            for btns in self.movie_card_buttons[movie_id]:

                fav_btn = btns['fav']
                unfav_btn = btns['unfav']

                if movie_id in favs:

                    fav_btn.setStyleSheet(
                        "background-color: #a6e3a1; "
                        "color: #11111b; "
                        "padding: 6px; "
                        "border-radius: 5px; "
                        "font-weight: bold;"
                    )

                else:

                    fav_btn.setStyleSheet(
                        "background-color: #45475a; "
                        "padding: 6px; "
                        "border-radius: 5px; "
                        "color: #cdd6f4;"
                    )

                if movie_id in unfavs:

                    unfav_btn.setStyleSheet(
                        "background-color: #f38ba8; "
                        "color: #11111b; "
                        "padding: 6px; "
                        "border-radius: 5px; "
                        "font-weight: bold;"
                    )

                else:

                    unfav_btn.setStyleSheet(
                        "background-color: #45475a; "
                        "padding: 6px; "
                        "border-radius: 5px; "
                        "color: #cdd6f4;"
                    )

        # Actualizează recomandările dacă sunt afișate.
        if self.tabs.currentIndex() == 1:
            self.load_recommendations()

    def clear_layout(self, layout):

        if layout is not None:

            while layout.count():

                item = layout.takeAt(0)

                widget = item.widget()

                if widget is not None:
                    widget.deleteLater()

                else:
                    self.clear_layout(item.layout())

    def add_separator(self, layout):

        layout.addSpacing(15)

        line = QFrame()
        line.setFrameShape(QFrame.HLine)

        line.setStyleSheet(
            "background-color: #45475a;"
        )

        layout.addWidget(line)
        layout.addSpacing(15)

    # ==========================================
    # 6. CATALOGUL DE FILME
    # ==========================================

    def filter_catalog(self):

        if self.current_user is None:
            return

        scroll_val = (
            self.scroll_catalog.verticalScrollBar().value()
        )

        query = self.search_input.text().lower()
        genre_filter = self.genre_combo.currentText()
        sort_mode = self.sort_combo.currentText()
        view_mode = self.view_combo.currentText()

        favs, unfavs = get_user_preferences(
            self.current_user
        )

        filtered = []

        for movie in self.all_movies_data:

            if query and query not in movie["title"].lower():
                continue

            if (
                genre_filter != "Toate genurile"
                and movie["genre"] != genre_filter
            ):
                continue

            if (
                view_mode == "Filme Favorite ❤️"
                and movie["id"] not in favs
            ):
                continue

            if (
                view_mode == "Filme Neplăcute 👎"
                and movie["id"] not in unfavs
            ):
                continue

            if (
                view_mode == "Neevaluate"
                and (
                    movie["id"] in favs
                    or movie["id"] in unfavs
                )
            ):
                continue

            filtered.append(movie)

        if sort_mode == "A-Z":
            filtered.sort(key=lambda x: x["title"])

        elif sort_mode == "Z-A":
            filtered.sort(
                key=lambda x: x["title"],
                reverse=True
            )

        elif sort_mode == "An (Nou-Vechi)":
            filtered.sort(
                key=lambda x: x["year"],
                reverse=True
            )

        elif sort_mode == "An (Vechi-Nou)":
            filtered.sort(key=lambda x: x["year"])

        self.render_catalog_cards(
            filtered,
            favs,
            unfavs
        )

        QTimer.singleShot(
            10,
            lambda: self.scroll_catalog.verticalScrollBar().setValue(
                scroll_val
            )
        )

    def render_catalog_cards(self, movies_list, favs, unfavs):

        self.clear_layout(self.catalog_layout)

        self.movie_card_buttons.clear()

        col, row = 0, 0
        max_cols = 2

        for movie in movies_list:

            card = self.create_movie_card(
                movie,
                favs,
                unfavs
            )

            self.catalog_layout.addWidget(
                card,
                row,
                col
            )

            col += 1

            if col >= max_cols:
                col = 0
                row += 1

    def create_movie_card(self, movie, favs, unfavs):

        card = QFrame()

        card.setStyleSheet(
            "background-color: #313244; "
            "border-radius: 8px; "
            "border: 1px solid #45475a;"
        )

        card.setMinimumHeight(130)

        layout = QVBoxLayout()
        layout.setContentsMargins(12, 12, 12, 12)

        title_lbl = QLabel(
            f"<b>{movie['title']}</b> ({movie['year']})"
        )

        title_lbl.setFont(
            QFont("Segoe UI", 12)
        )

        title_lbl.setStyleSheet(
            "border: none; color: #cdd6f4;"
        )

        title_lbl.setWordWrap(True)

        genre_lbl = QLabel(
            f"Gen: {movie['genre']}"
        )

        genre_lbl.setStyleSheet(
            "border: none; "
            "color: #a6adc8; "
            "font-size: 12px;"
        )

        btn_layout = QHBoxLayout()

        fav_btn = QPushButton("❤️ Fav")
        unfav_btn = QPushButton("👎 Nu")

        fav_btn.setCursor(Qt.PointingHandCursor)
        unfav_btn.setCursor(Qt.PointingHandCursor)

        if movie['id'] in favs:

            fav_btn.setStyleSheet(
                "background-color: #a6e3a1; "
                "color: #11111b; "
                "padding: 6px; "
                "border-radius: 5px; "
                "font-weight: bold;"
            )

        else:

            fav_btn.setStyleSheet(
                "background-color: #45475a; "
                "padding: 6px; "
                "border-radius: 5px; "
                "border: none; "
                "color: #cdd6f4;"
            )

        if movie['id'] in unfavs:

            unfav_btn.setStyleSheet(
                "background-color: #f38ba8; "
                "color: #11111b; "
                "padding: 6px; "
                "border-radius: 5px; "
                "font-weight: bold;"
            )

        else:

            unfav_btn.setStyleSheet(
                "background-color: #45475a; "
                "padding: 6px; "
                "border-radius: 5px; "
                "border: none; "
                "color: #cdd6f4;"
            )

        fav_btn.clicked.connect(
            lambda checked, m_id=movie['id']:
            self.set_preference(m_id, 'favorite')
        )

        unfav_btn.clicked.connect(
            lambda checked, m_id=movie['id']:
            self.set_preference(m_id, 'unfavorite')
        )

        btn_layout.addWidget(fav_btn)
        btn_layout.addWidget(unfav_btn)

        if movie['id'] not in self.movie_card_buttons:
            self.movie_card_buttons[movie['id']] = []

        self.movie_card_buttons[movie['id']].append({
            'fav': fav_btn,
            'unfav': unfav_btn
        })

        layout.addWidget(title_lbl)
        layout.addWidget(genre_lbl)
        layout.addStretch()
        layout.addLayout(btn_layout)

        card.setLayout(layout)

        return card

    # ==========================================
    # 7. RECOMANDĂRI ȘI PREFERINȚE PE GENURI
    # ==========================================

    def load_recommendations(self):

        if self.current_user is None:
            return

        scroll_val = (
            self.scroll_rec.verticalScrollBar().value()
        )

        self.clear_layout(self.recs_layout)

        favs, unfavs = get_user_preferences(
            self.current_user
        )

        users = load_users()

        movies = (
            self.all_movies_data
            or load_movies()
        )

        profile = get_genre_profile(
            self.current_user,
            users,
            movies
        )

        recommendations, similar_users = generate_recommendations(
            self.current_user,
            k=10,
            limit=5
        )

        # A. PREFERINȚE PE GENURI

        title_profile = QLabel("A. Preferințele tale pe genuri")
        title_profile.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title_profile.setStyleSheet(
            "color: #89b4fa; padding: 8px; border: none;"
        )
        self.recs_layout.addWidget(title_profile)

        if profile:
            profile_container = QFrame()
            profile_container.setStyleSheet("""
                QFrame {
                    background-color: #313244;
                    border: 1px solid #45475a;
                    border-radius: 10px;
                }
            """)

            profile_layout = QVBoxLayout(profile_container)
            profile_layout.setContentsMargins(15, 15, 15, 15)
            profile_layout.setSpacing(12)

            total_favorites = len(favs)
            subtitle = QLabel(
                f"Profil calculat pe baza celor {total_favorites} filme favorite."
            )
            subtitle.setStyleSheet(
                "color: #bac2de; font-size: 13px; border: none;"
            )
            profile_layout.addWidget(subtitle)

            for genre, weight in sorted(
                profile.items(),
                key=lambda item: item[1],
                reverse=True
            ):
                genre_card = QFrame()
                genre_card.setStyleSheet("""
                    QFrame {
                        background-color: #45475a;
                        border: none;
                        border-radius: 7px;
                    }
                """)

                genre_box = QVBoxLayout(genre_card)
                genre_box.setContentsMargins(12, 10, 12, 10)
                genre_box.setSpacing(7)

                header = QHBoxLayout()

                genre_name = QLabel(f"🎬 {genre}")
                genre_name.setFont(QFont("Segoe UI", 12, QFont.Bold))
                genre_name.setStyleSheet(
                    "color: #cdd6f4; border: none;"
                )

                percent = QLabel(f"{weight * 100:.1f}% din favorite")
                percent.setFont(QFont("Segoe UI", 11, QFont.Bold))
                percent.setStyleSheet(
                    "color: #a6e3a1; border: none;"
                )
                percent.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

                header.addWidget(genre_name)
                header.addStretch()
                header.addWidget(percent)
                genre_box.addLayout(header)

                progress = QProgressBar()
                progress.setRange(0, 100)
                progress.setValue(round(weight * 100))
                progress.setTextVisible(False)
                progress.setFixedHeight(12)
                progress.setStyleSheet("""
                    QProgressBar {
                        background-color: #1e1e2e;
                        border: none;
                        border-radius: 5px;
                    }
                    QProgressBar::chunk {
                        background-color: #89b4fa;
                        border-radius: 5px;
                    }
                """)
                genre_box.addWidget(progress)

                matching_users = [
                    user for user in similar_users
                    if genre in user.get("shared_genres", [])
                ]

                if matching_users:
                    users_label = QLabel(
                        "Utilizatori care au acest gen în comun:"
                    )
                    users_label.setStyleSheet(
                        "color: #bac2de; font-size: 11px; border: none;"
                    )
                    genre_box.addWidget(users_label)

                    for user in matching_users:
                        user_similarity = user["similarity"] * 100
                        user_label = QLabel(
                            f"👤 {user['username']} — "
                            f"{user_similarity:.1f}% similitudine"
                        )
                        user_label.setWordWrap(True)
                        user_label.setStyleSheet(
                            "color: #a6e3a1; font-size: 12px; "
                            "font-weight: bold; border: none;"
                        )
                        genre_box.addWidget(user_label)
                else:
                    no_users = QLabel(
                        "Nu există încă utilizatori cu acest gen în comun."
                    )
                    no_users.setWordWrap(True)
                    no_users.setStyleSheet(
                        "color: #a6adc8; font-size: 11px; border: none;"
                    )
                    genre_box.addWidget(no_users)

                profile_layout.addWidget(genre_card)

            self.recs_layout.addWidget(profile_container)

        else:
            info = QLabel(
                "Adaugă filme la Favorite pentru a-ți construi profilul de genuri."
            )
            info.setStyleSheet("color: #a6adc8; border: none;")
            self.recs_layout.addWidget(info)

        self.add_separator(self.recs_layout)

        # B. UTILIZATORI CU PREFERINȚE ASEMĂNĂTOARE

        title_users = QLabel(
            "B. Utilizatori cu preferințe asemănătoare"
        )

        title_users.setFont(
            QFont("Segoe UI", 16, QFont.Bold)
        )

        title_users.setStyleSheet(
            "color: #89b4fa; padding-bottom: 5px;"
        )

        self.recs_layout.addWidget(title_users)

        if similar_users:

            sim_scroll = QScrollArea()
            sim_scroll.setFixedHeight(155)
            sim_scroll.setWidgetResizable(True)

            sim_scroll.setStyleSheet(
                "background: transparent; border: none;"
            )

            sim_container = QWidget()

            sim_layout = QHBoxLayout(
                sim_container
            )

            for user in similar_users:

                user_card = QFrame()

                user_card.setStyleSheet(
                    "background-color: #313244; "
                    "border: 1px solid #45475a; "
                    "border-radius: 6px; "
                    "padding: 8px;"
                )

                user_card.setFixedWidth(245)

                user_box = QVBoxLayout(user_card)

                user_box.addWidget(
                    QLabel(f"👤 <b>{user['username']}</b>")
                )

                similarity_label = QLabel(
                    f"{user['similarity'] * 100:.1f}% similitudine"
                )

                similarity_label.setStyleSheet(
                    "color: #a6e3a1; font-weight: bold;"
                )

                user_box.addWidget(
                    similarity_label
                )

                shared = ", ".join(
                    user.get("shared_genres", [])
                ) or "Preferințe apropiate la filme"

                shared_label = QLabel(
                    f"Genuri comune: {shared}\n"
                    f"Filme evaluate în comun: {user['corated_count']}\n"
                    f"Favorite comune: {user['common_favs']}"
                )

                shared_label.setWordWrap(True)

                shared_label.setStyleSheet(
                    "color: #bac2de; font-size: 11px;"
                )

                user_box.addWidget(shared_label)

                sim_layout.addWidget(user_card)

            sim_layout.addStretch()

            sim_scroll.setWidget(
                sim_container
            )

            self.recs_layout.addWidget(
                sim_scroll
            )

        else:

            info = QLabel(
                "Momentan nu există alți utilizatori cu preferințe "
                "suficient de apropiate. Recomandările pe genuri pot "
                "funcționa și fără alți utilizatori."
            )

            info.setWordWrap(True)

            info.setStyleSheet(
                "color: #a6adc8;"
            )

            self.recs_layout.addWidget(info)

        self.add_separator(self.recs_layout)

        # C. FILME RECOMANDATE

        title_recs = QLabel(
            "C. Filme recomandate pentru tine"
        )

        title_recs.setFont(
            QFont("Segoe UI", 16, QFont.Bold)
        )

        title_recs.setStyleSheet(
            "color: #a6e3a1; padding-bottom: 5px;"
        )

        self.recs_layout.addWidget(title_recs)

        if not favs and not unfavs:

            info = QLabel(
                "Evaluează câteva filme din Catalog Filme "
                "pentru a primi recomandări personalizate."
            )

            info.setStyleSheet(
                "color: #a6adc8;"
            )

            self.recs_layout.addWidget(info)

        elif not recommendations:

            info = QLabel(
                "Nu există încă filme noi potrivite. "
                "Adaugă mai multe filme la Favorite sau revino "
                "după ce și alți utilizatori evaluează filme."
            )

            info.setWordWrap(True)

            info.setStyleSheet(
                "color: #a6adc8;"
            )

            self.recs_layout.addWidget(info)

        else:

            for item in recommendations[:5]:

                card = self.create_detailed_movie_card(
                    item["movie"],
                    favs,
                    unfavs,
                    item["stats"],
                    item["explanation"]
                )

                self.recs_layout.addWidget(card)

        self.recs_layout.addStretch()

        QTimer.singleShot(
            10,
            lambda: self.scroll_rec.verticalScrollBar().setValue(
                scroll_val
            )
        )

    # ==========================================
    # 8. CARDURI PENTRU FILME RECOMANDATE
    # ==========================================

    def create_detailed_movie_card(
        self,
        movie,
        favs,
        unfavs,
        stats,
        explanation
    ):

        card = QFrame()

        card.setStyleSheet(
            "background-color: #313244; "
            "border-radius: 8px; "
            "margin-bottom: 10px; "
            "border: 1px solid #89b4fa;"
        )

        layout = QVBoxLayout()

        layout.setContentsMargins(
            15, 15, 15, 15
        )

        header = QHBoxLayout()

        title_lbl = QLabel(
            f"<b>{movie['title']}</b> ({movie['year']})"
        )

        title_lbl.setFont(
            QFont("Segoe UI", 15)
        )

        title_lbl.setStyleSheet(
            "border: none;"
        )

        header.addWidget(title_lbl)
        header.addStretch()

        genre_lbl = QLabel(
            f"Gen: {movie['genre']}"
        )

        genre_lbl.setStyleSheet(
            "color: #bac2de; border: none;"
        )

        reason_title = QLabel("De ce îți recomandăm acest film:")
        reason_title.setStyleSheet(
            "color: #94e2d5; font-weight: bold; "
            "margin-top: 5px; border: none;"
        )

        reason_lbl = QLabel()
        if isinstance(explanation, (list, tuple)):
            reason_lbl.setText("\n".join(f"• {reason}" for reason in explanation))
        else:
            reason_lbl.setText(f"• {explanation}")

        reason_lbl.setStyleSheet(
            "color: #bac2de; "
            "margin-top: 3px; "
            "border: none;"
        )
        reason_lbl.setWordWrap(True)

        btn_layout = QHBoxLayout()

        fav_btn = QPushButton(
            "❤️ Adaugă la Favorite"
        )

        unfav_btn = QPushButton(
            "👎 Nu îmi place"
        )

        fav_btn.setCursor(
            Qt.PointingHandCursor
        )

        unfav_btn.setCursor(
            Qt.PointingHandCursor
        )

        if movie['id'] in favs:

            fav_btn.setStyleSheet(
                "background-color: #a6e3a1; "
                "color: #11111b; "
                "padding: 6px 15px; "
                "border-radius: 5px; "
                "font-weight: bold;"
            )

        else:

            fav_btn.setStyleSheet(
                "background-color: #45475a; "
                "padding: 6px 15px; "
                "border-radius: 5px; "
                "border: none; "
                "color: #cdd6f4;"
            )

        if movie['id'] in unfavs:

            unfav_btn.setStyleSheet(
                "background-color: #f38ba8; "
                "color: #11111b; "
                "padding: 6px 15px; "
                "border-radius: 5px; "
                "font-weight: bold;"
            )

        else:

            unfav_btn.setStyleSheet(
                "background-color: #45475a; "
                "padding: 6px 15px; "
                "border-radius: 5px; "
                "border: none; "
                "color: #cdd6f4;"
            )

        fav_btn.clicked.connect(
            lambda checked, m_id=movie['id']:
            self.set_preference(m_id, 'favorite')
        )

        unfav_btn.clicked.connect(
            lambda checked, m_id=movie['id']:
            self.set_preference(m_id, 'unfavorite')
        )

        if movie['id'] not in self.movie_card_buttons:
            self.movie_card_buttons[movie['id']] = []

        self.movie_card_buttons[movie['id']].append({
            'fav': fav_btn,
            'unfav': unfav_btn
        })

        btn_layout.addWidget(fav_btn)
        btn_layout.addWidget(unfav_btn)
        btn_layout.addStretch()

        layout.addLayout(header)
        layout.addWidget(genre_lbl)
        layout.addWidget(reason_title)
        layout.addWidget(reason_lbl)
        layout.addSpacing(10)
        layout.addLayout(btn_layout)

        card.setLayout(layout)

        return card


# ==========================================
# 9. PORNIREA APLICAȚIEI
# ==========================================

if __name__ == '__main__':

    app = QApplication(sys.argv)

    ex = MovieApp()

    ex.show()

    sys.exit(app.exec_())