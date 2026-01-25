from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity


ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "backend" / "data"
ARTIFACTS_DIR = ROOT / "backend" / "artifacts"


def _require_file(p: Path) -> None:
    if not p.exists():
        raise FileNotFoundError(
            f"Missing required file: {p}\n"
            "Place `Books.csv`, `Users.csv`, `Ratings.csv` into `backend/data/`."
        )


def main() -> None:
    books_path = DATA_DIR / "Books.csv"
    users_path = DATA_DIR / "Users.csv"
    ratings_path = DATA_DIR / "Ratings.csv"

    _require_file(books_path)
    _require_file(users_path)
    _require_file(ratings_path)

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    books = pd.read_csv(books_path)
    users = pd.read_csv(users_path)  # noqa: F841 (kept for parity with notebook)
    ratings = pd.read_csv(ratings_path)

    # === Reproduce notebook pipeline ===
    ratings_with_name = ratings.merge(books, on="ISBN")

    ratings_with_name["Book-Rating"] = pd.to_numeric(
        ratings_with_name["Book-Rating"], errors="coerce"
    )
    ratings_with_name.dropna(subset=["Book-Rating"], inplace=True)
    ratings_with_name["Book-Rating"] = ratings_with_name["Book-Rating"].astype(int)

    # Popularity table
    num_rating_df = (
        ratings_with_name.groupby("Book-Title")
        .count()["Book-Rating"]
        .reset_index()
        .rename(columns={"Book-Rating": "num_ratings"})
    )

    df_temp = ratings_with_name.copy(deep=True)
    df_temp["Book-Rating"] = pd.to_numeric(df_temp["Book-Rating"], errors="coerce")
    df_temp.dropna(subset=["Book-Rating"], inplace=True)
    df_temp["Book-Rating"] = df_temp["Book-Rating"].astype(float)
    avg_rating_df = (
        df_temp.groupby("Book-Title")["Book-Rating"]
        .mean()
        .reset_index()
        .rename(columns={"Book-Rating": "avg_ratings"})
    )

    popular_df = num_rating_df.merge(avg_rating_df, on="Book-Title")
    popular_df = (
        popular_df[popular_df["num_ratings"] >= 250]
        .sort_values("avg_ratings", ascending=False)
        .head(50)
    )
    popular_df = (
        popular_df.merge(books, on="Book-Title")
        .drop_duplicates("Book-Title")[
            ["Book-Title", "Book-Author", "Image-URL-M", "num_ratings", "avg_ratings"]
        ]
    )

    popular = [
        {
            "title": r["Book-Title"],
            "author": r["Book-Author"],
            "image": r["Image-URL-M"],
            "num_ratings": int(r["num_ratings"]),
            "avg_rating": float(r["avg_ratings"]),
        }
        for _, r in popular_df.iterrows()
    ]

    # Collaborative filtering
    x = ratings_with_name.groupby("User-ID").count()["Book-Rating"] > 200
    padhe_likhe_users = x[x].index
    filtered_rating = ratings_with_name[ratings_with_name["User-ID"].isin(padhe_likhe_users)]

    y = filtered_rating.groupby("Book-Title").count()["Book-Rating"] >= 50
    famous_books = y[y].index
    final_ratings = filtered_rating[filtered_rating["Book-Title"].isin(famous_books)]

    pt = final_ratings.pivot_table(index="Book-Title", columns="User-ID", values="Book-Rating")
    pt.fillna(0, inplace=True)

    similarity_scores = cosine_similarity(pt).astype(np.float32)
    titles = list(pt.index)
    titles_set = set(titles)

    # Metadata for title cards
    books_meta = (
        books.drop_duplicates("Book-Title")[["Book-Title", "Book-Author", "Image-URL-M"]]
        .rename(columns={"Book-Title": "title", "Book-Author": "author", "Image-URL-M": "image"})
    )
    # Keep only metadata for titles present in the model index
    books_meta = books_meta[books_meta["title"].isin(titles_set)]

    # Save artifacts
    (ARTIFACTS_DIR / "pt_index.json").write_text(
        json.dumps(titles, ensure_ascii=False), encoding="utf-8"
    )
    np.save(ARTIFACTS_DIR / "similarity.npy", similarity_scores)
    books_meta.to_csv(ARTIFACTS_DIR / "books_meta.csv", index=False, encoding="utf-8")
    (ARTIFACTS_DIR / "popular.json").write_text(
        json.dumps(popular, ensure_ascii=False), encoding="utf-8"
    )

    print(f"Wrote artifacts to: {ARTIFACTS_DIR}")
    print(f"- titles: {len(titles)}")
    print(f"- similarity matrix: {similarity_scores.shape}")
    print(f"- popular: {len(popular)}")


if __name__ == "__main__":
    main()

