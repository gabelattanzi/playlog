import os
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, abort, render_template, request

import rawg

load_dotenv(Path(__file__).resolve().with_name(".env"))

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "playlog-dev-key")


@app.template_filter("nice_date")
def nice_date(value):
    """Turn '2012-10-22' into 'Oct 22, 2012'. Missing dates show as 'TBA'."""
    if not value:
        return "TBA"
    try:
        d = date.fromisoformat(value)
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
    return render_template("collection.html")


@app.get("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    app.run(debug=True)
