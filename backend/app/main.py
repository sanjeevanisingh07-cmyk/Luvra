import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.recommendations import router as recommendation_router

app = FastAPI(
    title="Luvra API",
    description="An AI-powered game discovery platform.",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "games.json"

app.include_router(recommendation_router, tags=["Recommendations"])

@app.get("/")
def home():
    return {
        "message": "Welcome to Luvra!",
        "tagline": "Find games by mixing what you love."
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/games")
def get_games():
    with open(DATA_FILE, "r", encoding="utf-8-sig") as file:
        games = json.load(file)

    return {
        "total": len(games),
        "games": games
    }
