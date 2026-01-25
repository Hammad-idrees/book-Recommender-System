<<<<<<< HEAD
# book-Recommender-System
This book recommender system analyzes user–book interactions to suggest similar books using collaborative filtering. The model is trained offline and exposed through a Flask API, while a React frontend provides an interactive interface for users to search books and view personalized recommendations
=======
# Book Recommender Engine (React + FastAPI)

This project serves a **book recommender website**:

- **Frontend**: React (Vite)
- **Backend**: FastAPI (Python)
- **Model**: item–item collaborative filtering (cosine similarity) reproduced from `notebooks/book_recommender_system.ipynb`

## Folder structure

- `frontend/` React UI
- `backend/` FastAPI API + scripts
- `notebooks/` original notebook

## Prerequisites

- Python 3.10+ recommended
- Node.js 18+ recommended

## 1) Put the dataset CSVs

Place these files in `backend/data/`:

- `Books.csv`
- `Users.csv`
- `Ratings.csv`

These are intentionally **gitignored**.

If `backend/data/` doesn't exist yet, create it.

## 2) Build model artifacts (one-time, or whenever data changes)

From repo root:

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r backend/requirements.txt
python backend/scripts/build_artifacts.py
```

This creates `backend/artifacts/` (also gitignored).

### Convenience (Windows PowerShell)

From repo root:

```powershell
.\backend\build_artifacts.ps1
```

## 3) Run the backend

```bash
.\.venv\Scripts\activate
uvicorn backend.app.main:app --reload --port 8000
```

API is at `http://localhost:8000`.

### Convenience (Windows PowerShell)

```powershell
.\backend\run_backend.ps1
```

## 4) Run the frontend

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

UI is typically at `http://localhost:5173`.

Note: the frontend dev server proxies `/api/*` to `http://localhost:8000` via `frontend/vite.config.js`.

## API endpoints

- `GET /api/health`
- `GET /api/popular`
- `GET /api/search?query=...&limit=10`
- `GET /api/recommend?title=...&k=5`

>>>>>>> 7faa619 (Initial commit)
