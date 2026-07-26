"""FastAPI entry point for Clauder's product-oriented API."""

from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel, Field

from clauder_product.graph import recommend_collaborators

load_dotenv()

app = FastAPI(title="Clauder", version="0.1.0")


class RecommendationRequest(BaseModel):
    requester_id: str = Field(..., examples=["dev001"])


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/recommendations")
def recommendations(request: RecommendationRequest) -> dict[str, Any]:
    return recommend_collaborators(request.requester_id)
