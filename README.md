# Book Recommender System (React + FastAPI)

A full‑stack **book recommender website**:

- **Frontend**: React (Vite) UI with search/autocomplete and interactive recommendations
- **Backend**: FastAPI (Python) serving REST APIs
- **Model**: item–item collaborative filtering using **cosine similarity** (reproduced from `notebooks/book_recommender_system.ipynb`)

## Features

- Search book titles with autocomplete (keyboard-friendly)
- Get Top‑K similar book recommendations
- “Popular books” carousel/grid
- Smooth UI animations + loading skeletons

- <img width="1892" height="866" alt="Screenshot 2026-01-26 030512" src="https://github.com/user-attachments/assets/645ccbe0-62d1-46bf-a0ba-01f9d1554d61" />
<img width="1894" height="873" alt="Screenshot 2026-01-26 030529" src="https://github.com/user-attachments/assets/d387c229-cef3-4d6a-b3ce-0a3288873e7a" />


## Tech stack

- **Frontend**: React + Vite
- **Backend**: FastAPI + Uvicorn
- **ML/Data**: pandas, NumPy, scikit‑learn

## Project structure

```
book-recommender-engine/
  backend/
    app/              # FastAPI app
    scripts/          # Artifact builder
    requirements.txt
  frontend/
    src/              # React app
  notebooks/
    book_recommender_system.ipynb
```

## Setup (local)

### 1) Put the dataset CSVs

Create `backend/data/` and place:

- `Books.csv`
- `Users.csv`
- `Ratings.csv`

Notes:
- `backend/data/` is **gitignored** (do not push datasets to GitHub).
- This project expects the Book‑Crossing style schema used in the notebook.

### 2) Build model artifacts

This precomputes the pivot table index + similarity matrix for fast API startup.

#### Option A: Windows PowerShell (recommended)

From repo root:

```powershell
.\backend\build_artifacts.ps1
```

#### Option B: Manual

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r backend/requirements.txt
python backend/scripts/build_artifacts.py
```

Artifacts are written to `backend/artifacts/` (also gitignored).

### 3) Run the backend

#### Option A: Windows PowerShell

```powershell
.\backend\run_backend.ps1
```

#### Option B: Manual

```bash
.\.venv\Scripts\activate
uvicorn backend.app.main:app --reload --port 8000
```

Backend runs at `http://localhost:8000`.

### 4) Run the frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

Note: the frontend dev server proxies `/api/*` to the backend via `frontend/vite.config.js`.

## API endpoints

- `GET /api/health`
- `GET /api/popular`
- `GET /api/search?query=...&limit=10`
- `GET /api/recommend?title=...&k=5`

## Model notes

The artifact builder reproduces the notebook logic:\n
- filter users with >200 ratings\n
- filter books with >=50 ratings\n
- build `Book-Title × User-ID` pivot table and compute cosine similarity\n
- recommend the most similar titles

