# Netfllix — Movie Recommender System

A full-stack movie recommender system built on the real **Netflix Prize dataset**,
powered by **Funk-SVD Matrix Factorization** (RMSE 0.9242 on 1.4M held-out ratings).

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.137-green)
![React](https://img.shields.io/badge/React-19-blue)
![Docker](https://img.shields.io/badge/Docker-Hub-blue)

---

## Quick Start (Docker)

```bash
# Pull and run from Docker Hub
docker pull yubraj101/netfllix-backend:latest
docker pull yubraj101/netfllix-frontend:latest

# Clone repo and run
git clone https://github.com/yubraj101/netflix-recommender-system.git
cd netflix-recommender-system

# Add your TMDB API key
echo "TMDB_API_KEY=your_key_here" > .env

docker-compose up
```

Open **http://localhost** in your browser.

> Note: You need to run notebooks 01 and 02 first to generate the processed data files,
> since the raw Netflix Prize dataset cannot be distributed.

---

## Docker Hub

| Image    | Link                                                                                |
| -------- | ----------------------------------------------------------------------------------- |
| Backend  | [yubraj101/netfllix-backend](https://hub.docker.com/r/yubraj101/netfllix-backend)   |
| Frontend | [yubraj101/netfllix-frontend](https://hub.docker.com/r/yubraj101/netfllix-frontend) |

---

## Features

- **Funk-SVD Matrix Factorization** trained on 99M real ratings with Numba JIT
- **Cold-Start Solution** via fold-in technique (personalized from 5 ratings, no retraining)
- **Profile Borrowing** — instant personalization using real historical viewing profiles
- **TMDB Integration** — real movie posters with persistent disk cache
- **JWT Authentication** with bcrypt password hashing
- **5 Curated Movie Rows** — Trending, Top Rated, Recently Added, Hidden Gems, Recommended For You
- **Netflix-inspired UI** with dark theme, horizontal scrolling rows, and star ratings

---

## Model Results

| Model                          | RMSE       | Evaluated On             |
| ------------------------------ | ---------- | ------------------------ |
| Global Mean                    | 1.1296     | Full test set            |
| Global Mean + Bias             | 0.9951     | Full test set            |
| Item-CF (bias corrected)       | 0.9415     | 5,000 sample             |
| SVD (k=60)                     | 0.9536     | 5,000 sample             |
| **Funk-SVD (k=50, 15 epochs)** | **0.9242** | **Full test set (1.4M)** |

---

## Dataset

| Stat          | Value       |
| ------------- | ----------- |
| Movies        | 17,770      |
| Users         | 480,189     |
| Total Ratings | 100,480,507 |
| Train         | 99,072,112  |
| Test          | 1,408,395   |
| Sparsity      | 98.82%      |

---

## Architecture

Netflix Prize Dataset (100M ratings)

↓

Data Pipeline → Parquet (Polars, PyArrow)

↓

Funk-SVD Training (Numba JIT, ~15 min on M1)

↓

FastAPI Backend (Auth, Movies, Recommendations, Ratings)

↓

React Frontend (Vite, Tailwind CSS v4, nginx)

↓

Docker Compose (backend + frontend)

---

## Project Structure

netflix-recommender-system/

├── notebooks/ # 9 Jupyter notebooks (data understanding → final model)

├── src/ # Production Python package

│ ├── data/ # Parser, preprocessor, validator, splitter

│ ├── models/ # Baseline, Item-CF, SVD, Funk-SVD classes

│ ├── evaluation/ # RMSE, MAE, evaluator

│ ├── recommender/ # Recommendation generator

│ └── utils/ # Constants, helpers

├── api/ # FastAPI backend

│ ├── routes/ # Auth, movies, recommendations, ratings, profiles

│ ├── schemas/ # Pydantic response models

│ └── middleware/ # CORS

├── frontend/ # React Netflix-clone UI

│ └── netflix-clone/ # Vite + React + Tailwind

├── tests/ # 13 unit tests (pytest)

├── configs/ # YAML configs (data, model, experiment)

├── experiments/ # results.csv tracking all 15 experiments

├── Dockerfile # Backend container

└── docker-compose.yml # Full stack orchestration

---

## Tech Stack

**ML/Data:** Polars · PyArrow · NumPy · SciPy · Scikit-learn · Numba · Implicit

**Backend:** FastAPI · Uvicorn · SQLAlchemy · SQLite · Python-Jose · bcrypt · TMDB API

**Frontend:** React · Vite · Tailwind CSS v4 · React Router · Axios · nginx

**Infrastructure:** Docker · Docker Compose

---

## Manual Setup

```bash
# Backend
git clone https://github.com/yubraj101/netflix-recommender-system.git
cd netflix-recommender-system

uv venv --python 3.11
source .venv/bin/activate
pip install -r requirements.txt

# Add .env with your TMDB API key
echo "TMDB_API_KEY=your_key_here" > .env

# Run notebooks 01 and 02 to generate processed data, then:
uvicorn api.main:app --reload

# Frontend (separate terminal)
cd frontend/netflix-clone
npm install
npm run dev
```

---

## Author

**Yubraj Parajuli**
Computer Engineering Graduate · Pokhara University
Applied AI & Data Science · SocrateAI

---

## Acknowledgements

- Netflix Prize dataset (Netflix, Inc.)
- The Movie Database (TMDB) for poster images
- Simon Funk for the original SGD-based matrix factorization approach
  EOF
