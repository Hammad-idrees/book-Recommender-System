from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Artifacts:
    titles: list[str]
    similarity: np.ndarray  # shape (n_titles, n_titles)
    books_meta: pd.DataFrame  # columns: title, author, image
    popular: list[dict[str, Any]]

    # derived
    title_to_index: dict[str, int]
    title_lower_to_title: dict[str, str]


def _normalize_title(title: str) -> str:
    return " ".join(title.strip().lower().split())


def load_artifacts(artifacts_dir: str) -> Artifacts:
    pt_index_path = os.path.join(artifacts_dir, "pt_index.json")
    similarity_path = os.path.join(artifacts_dir, "similarity.npy")
    books_meta_path = os.path.join(artifacts_dir, "books_meta.csv")
    popular_path = os.path.join(artifacts_dir, "popular.json")

    missing = [
        p
        for p in [pt_index_path, similarity_path, books_meta_path, popular_path]
        if not os.path.exists(p)
    ]
    if missing:
        raise FileNotFoundError(
            "Missing model artifacts. Run `python backend/scripts/build_artifacts.py` "
            f"after placing CSVs in `backend/data/`. Missing: {missing}"
        )

    titles = json.loads(open(pt_index_path, "r", encoding="utf-8").read())
    similarity = np.load(similarity_path)
    books_meta = pd.read_csv(books_meta_path)
    popular = json.loads(open(popular_path, "r", encoding="utf-8").read())

    title_to_index = {t: i for i, t in enumerate(titles)}
    title_lower_to_title: dict[str, str] = {}
    for t in titles:
        key = _normalize_title(t)
        title_lower_to_title.setdefault(key, t)

    return Artifacts(
        titles=titles,
        similarity=similarity,
        books_meta=books_meta,
        popular=popular,
        title_to_index=title_to_index,
        title_lower_to_title=title_lower_to_title,
    )


def find_canonical_title(artifacts: Artifacts, title: str) -> str | None:
    key = _normalize_title(title)
    return artifacts.title_lower_to_title.get(key)


def search_titles(artifacts: Artifacts, query: str, limit: int) -> list[str]:
    q = _normalize_title(query)
    if not q:
        return []

    # simple substring match over normalized titles; fast enough for ~700 titles
    matches: list[str] = []
    for t in artifacts.titles:
        if q in _normalize_title(t):
            matches.append(t)
            if len(matches) >= limit:
                break
    return matches


def get_meta_by_title(artifacts: Artifacts, title: str) -> dict[str, Any]:
    # books_meta may contain duplicates; take first match
    row = artifacts.books_meta.loc[artifacts.books_meta["title"] == title]
    if len(row) == 0:
        return {"title": title, "author": None, "image": None}
    r0 = row.iloc[0].to_dict()
    return {"title": r0.get("title"), "author": r0.get("author"), "image": r0.get("image")}


def recommend(artifacts: Artifacts, title: str, k: int) -> list[dict[str, Any]]:
    idx = artifacts.title_to_index[title]
    sims = artifacts.similarity[idx]
    # top-k excluding self
    top = np.argsort(sims)[::-1]
    out: list[dict[str, Any]] = []
    for j in top:
        if int(j) == int(idx):
            continue
        out.append({**get_meta_by_title(artifacts, artifacts.titles[int(j)]), "score": float(sims[int(j)])})
        if len(out) >= k:
            break
    return out

