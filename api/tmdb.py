"""
TMDB (The Movie Database) integration for fetching movie poster images.
Includes a persistent disk cache (in addition to in-memory) so poster
URLs survive server restarts and don't need to be re-fetched every time.
"""

import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

TMDB_API_KEY = os.getenv("TMDB_API_KEY")
TMDB_SEARCH_URL = "https://api.themoviedb.org/3/search/movie"
TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w342"

CACHE_FILE = Path(__file__).resolve().parent.parent / "models" / "poster_cache.json"

# In-memory cache, loaded from disk at startup, written back on every new entry
_poster_cache: dict[str, str | None] = {}


def _cache_key(title: str, year: int | None) -> str:
    return f"{title}|||{year}"


def _load_cache_from_disk() -> None:
    global _poster_cache
    if CACHE_FILE.exists():
        try:
            with open(CACHE_FILE, "r") as f:
                _poster_cache = json.load(f)
            print(f"Loaded {len(_poster_cache)} cached posters from disk")
        except (json.JSONDecodeError, OSError):
            _poster_cache = {}


def _save_cache_to_disk() -> None:
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(CACHE_FILE, "w") as f:
            json.dump(_poster_cache, f)
    except OSError:
        pass


_load_cache_from_disk()


def get_poster_url(title: str, year: int | None = None) -> str | None:
    """
    Search TMDB for a movie by title (and optionally year) and return
    its poster URL, or None if not found. Cached both in memory and
    on disk so repeated requests (and server restarts) are instant.
    """
    cache_key = _cache_key(title, year)
    if cache_key in _poster_cache:
        return _poster_cache[cache_key]

    if not TMDB_API_KEY:
        _poster_cache[cache_key] = None
        return None

    params = {"api_key": TMDB_API_KEY, "query": title}
    if year:
        params["year"] = year

    poster_url = None
    try:
        response = requests.get(TMDB_SEARCH_URL, params=params, timeout=3)
        response.raise_for_status()
        results = response.json().get("results", [])

        if results and results[0].get("poster_path"):
            poster_url = TMDB_IMAGE_BASE_URL + results[0]["poster_path"]

    except requests.RequestException:
        pass

    _poster_cache[cache_key] = poster_url
    _save_cache_to_disk()
    return poster_url
