from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from .artifacts import Artifacts, find_canonical_title, load_artifacts, recommend, search_titles
from .config import get_settings


settings = get_settings()
app = FastAPI(title="Book Recommender API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ARTIFACTS: Artifacts | None = None


@app.on_event("startup")
def _startup() -> None:
    global ARTIFACTS
    ARTIFACTS = load_artifacts(settings.artifacts_dir)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/popular")
def popular() -> list[dict]:
    if ARTIFACTS is None:
        raise HTTPException(status_code=503, detail="Artifacts not loaded")
    return ARTIFACTS.popular


@app.get("/api/search")
def search(
    query: str = Query(..., min_length=1),
    limit: int = Query(10, ge=1, le=50),
) -> list[dict[str, str]]:
    if ARTIFACTS is None:
        raise HTTPException(status_code=503, detail="Artifacts not loaded")
    titles = search_titles(ARTIFACTS, query=query, limit=limit)
    return [{"title": t} for t in titles]


@app.get("/api/recommend")
def recommend_api(
    title: str = Query(..., min_length=1),
    k: int = Query(5, ge=1, le=20),
) -> list[dict]:
    if ARTIFACTS is None:
        raise HTTPException(status_code=503, detail="Artifacts not loaded")

    canonical = find_canonical_title(ARTIFACTS, title)
    if canonical is None:
        suggestions = search_titles(ARTIFACTS, query=title, limit=10)
        raise HTTPException(
            status_code=404,
            detail={"message": f"Book '{title}' not found in the model index.", "suggestions": suggestions},
        )

    return recommend(ARTIFACTS, canonical, k=k)

