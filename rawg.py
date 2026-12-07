"""Helpers for the RAWG Video Games Database API (https://rawg.io/apidocs).

Every request needs the API key from the RAWG_API_KEY environment variable,
which app.py loads from the .env file.
"""
import os
from functools import cache

import requests

BASE_URL = "https://api.rawg.io/api"
TIMEOUT = 15  # seconds to wait for RAWG, which can be slow at busy times


class RawgError(Exception):
    """RAWG couldn't be reached or returned an error. The message is safe to show users."""


class GameNotFound(RawgError):
    """RAWG has no game with the requested ID."""


def _get(path, **params):
    """Send a GET request to RAWG and return the decoded JSON."""
    key = os.environ.get("RAWG_API_KEY")
    if not key:
        raise RawgError("No RAWG API key is set. Add RAWG_API_KEY to the .env file.")
    params["key"] = key

    # "from None" hides the original exception, whose message includes the
    # full URL and therefore the API key.
    try:
        response = requests.get(BASE_URL + path, params=params, timeout=TIMEOUT)
    except requests.Timeout:
        raise RawgError("RAWG took too long to respond. Try again in a moment.") from None
    except requests.RequestException:
        raise RawgError("Couldn't reach RAWG. Check your internet connection.") from None

    if response.status_code == 401:
        raise RawgError("RAWG rejected the API key. Check RAWG_API_KEY in the .env file.")
    if response.status_code == 404:
        raise GameNotFound("RAWG doesn't have a game with that ID.")
    if response.status_code == 429:
        raise RawgError("PlayLog hit RAWG's request limit. Try again later.")
    if not response.ok:
        raise RawgError(f"RAWG returned an error (HTTP {response.status_code}). Try again later.")
    return response.json()


def _summary(game):
    """Keep only the fields PlayLog uses from a RAWG game object."""
    return {
        "rawg_id": game["id"],
        "slug": game["slug"],
        "title": game["name"],
        "released": game.get("released"),  # "YYYY-MM-DD" or None
        "cover_url": game.get("background_image"),  # can be None
        "libraries": game.get("added") or 0,  # how many RAWG users have saved it
        "platforms": [
            {"rawg_id": p["platform"]["id"], "name": p["platform"]["name"]}
            for p in game.get("platforms") or []
        ],
    }


def search_games(query, page=1, page_size=20):
    """Return one page of games whose titles match `query`."""
    try:
        data = _get("/games", search=query, page=page, page_size=page_size)
    except GameNotFound:  # RAWG sends a 404 for a page past the last one
        return {"games": [], "total": 0, "has_next": False}
    return {
        "games": [_summary(game) for game in data["results"]],
        "total": data["count"],
        "has_next": bool(data["next"]),
    }


def get_game(rawg_id):
    """Return details for one game, including its description."""
    game = _get(f"/games/{rawg_id}")
    details = _summary(game)
    details["description"] = game.get("description_raw") or ""
    details["genres"] = [g["name"] for g in game.get("genres") or []]
    details["developers"] = [d["name"] for d in game.get("developers") or []]
    details["website"] = game.get("website") or ""
    return details


@cache  # the list rarely changes, so only fetch it once each time the app runs
def get_platforms():
    """Return every platform RAWG knows about, sorted by name."""
    platforms = []
    page = 1
    while page:
        data = _get("/platforms", page=page, page_size=40)  # 40 is RAWG's maximum
        platforms += [{"rawg_id": p["id"], "name": p["name"]} for p in data["results"]]
        page = page + 1 if data["next"] else None
    return sorted(platforms, key=lambda p: p["name"].lower())


if __name__ == "__main__":
    # Quick manual test: python rawg.py "hotline miami"
    import sys

    from dotenv import load_dotenv

    load_dotenv()
    for g in search_games(" ".join(sys.argv[1:]) or "hotline miami", page_size=5)["games"]:
        names = ", ".join(p["name"] for p in g["platforms"])
        print(f"{g['rawg_id']:>7}  {g['title']}  ({g['released']})  [{names}]")
