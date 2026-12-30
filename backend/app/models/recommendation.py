from pydantic import BaseModel, Field


class RecommendationRequest(BaseModel):
    query: str = Field(min_length=3, max_length=1000)
    top_n: int = Field(default=3, ge=1, le=10)
