import os
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, abort, render_template, request

import database
import rawg
from database import get_db

load_dotenv(Path(__file__).resolve().with_name(".env"))

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "playlog-dev-key")
database.init_app(app)

# Status codes stored in the database, with the label and Bootstrap color shown for each.
STATUSES = {
    "want_to_play": {"label": "Want to Play", "color": "secondary"},
    "playing": {"label": "Playing", "color": "primary"},
    "completed": {"label": "Completed", "color": "success"},
    "dropped": {"label": "Dropped", "color": "danger"},
}


@app.context_processor
def add_template_globals():
    """Make STATUSES available in every template."""
    return {"STATUSES": STATUSES}


@app.template_filter("nice_date")
def nice_date(value):
    """Turn '2012-10-22' (or '2012-10-22 18:30:00') into 'Oct 22, 2012'. Missing dates show as 'TBA'."""
    if not value:
        return "TBA"
    try:
        d = date.fromisoformat(value[:10])
    except ValueError:
        return value
    return f"{d:%b} {d.day}, {d.year}"


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/search")
def search():
    query = request.args.get("q", "").strip()
    results = []
    error = None
    if query:
        try:
            results = rawg.search_games(query)
        except rawg.RawgError as e:
            error = str(e)
    return render_template("search.html", query=query, results=results, error=error)


@app.get("/games/<int:rawg_id>")
def game_details(rawg_id):
    try:
        game = rawg.get_game(rawg_id)
    except rawg.GameNotFound:
        abort(404)
    except rawg.RawgError as e:
        return render_template("game.html", game=None, error=str(e)), 502
    return render_template("game.html", game=game, error=None)


@app.get("/collection")
def collection():
    entries = get_db().execute("""
        SELECT e.id, e.status, e.added_at,
               g.rawg_id, g.title, g.released, g.cover_url,
               p.name AS platform
        FROM collection_entries AS e
        JOIN games     AS g ON g.id = e.game_id
        JOIN platforms AS p ON p.id = e.platform_id
        ORDER BY e.added_at DESC, e.id DESC
    """).fetchall()
    return render_template("collection.html", entries=entries)


@app.get("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    app.run(debug=True)
