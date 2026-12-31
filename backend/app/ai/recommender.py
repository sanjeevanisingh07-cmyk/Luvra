import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


DATA_FILE = Path(__file__).resolve().parents[3] / "data" / "games.json"

# Load the embedding model once
model = SentenceTransformer("all-MiniLM-L6-v2")


def load_games():
    with open(DATA_FILE, "r", encoding="utf-8-sig") as file:
        return json.load(file)


def create_game_text(game):
    return (
        f"{game['title']}. "
        f"{game['description']} "
        f"Genres: {', '.join(game['genres'])}. "
        f"Mechanics: {', '.join(game['mechanics'])}. "
        f"Mood: {', '.join(game['mood'])}."
    )


# Load games and generate embeddings once
games = load_games()

game_texts = [
    create_game_text(game) for game in games
]

game_embeddings = model.encode(
    game_texts,
    convert_to_numpy=True
)


def recommend_games(user_query, top_n=3):
    query_embedding = model.encode(
        [user_query],
        convert_to_numpy=True
    )

    similarities = cosine_similarity(
        query_embedding,
        game_embeddings
    )[0]

    ranked_indices = np.argsort(similarities)[::-1][:top_n]

    recommendations = []

    for index in ranked_indices:
        game = games[index].copy()

        game["similarity_score"] = round(
            float(similarities[index]), 4
        )

        recommendations.append(game)

    return recommendations
