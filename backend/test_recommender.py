from app.ai.recommender import recommend_games

query = (
    "I want an open-world game with exploration, "
    "resource gathering, crafting and a mysterious atmosphere."
)

results = recommend_games(query, top_n=3)

print("\nLuvra Recommendations")
print("=" * 40)

for game in results:
    print(f"\nGame: {game['title']}")
    print(f"Similarity: {game['similarity_score']}")
    print(f"Description: {game['description']}")
