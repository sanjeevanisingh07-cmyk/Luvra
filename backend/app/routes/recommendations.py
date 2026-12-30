from fastapi import APIRouter, HTTPException

from app.ai.recommender import recommend_games
from app.models.recommendation import RecommendationRequest

router = APIRouter()


@router.post("/recommend")
def get_recommendations(request: RecommendationRequest):
    try:
        results = recommend_games(
            user_query=request.query,
            top_n=request.top_n
        )

        return {
            "query": request.query,
            "total": len(results),
            "recommendations": results
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Recommendation failed: {str(error)}"
        )
