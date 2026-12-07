import os 
import sqlite3
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, url_for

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

RESULTS_PER_PAGE = 20

# Search results saved by fewer RAWG users than this are usually fan-made or junk
# entries, so the search page tucks them behind a button.
MIN_LIBRARIES = 5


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
    db = get_db()
    counts = dict.fromkeys(STATUSES, 0)  # so statuses with no entries show 0
    for row in db.execute("SELECT status, COUNT(*) AS total FROM collection_entries GROUP BY status"):
        counts[row["status"]] = row["total"]

    playing = db.execute("""
        SELECT g.rawg_id, g.title, g.cover_url, p.name AS platform
        FROM collection_entries AS e
        JOIN games     AS g ON g.id = e.game_id
        JOIN platforms AS p ON p.id = e.platform_id
        WHERE e.status = 'playing'
        ORDER BY e.added_at DESC, e.id DESC
        LIMIT 4
    """).fetchall()
    return render_template("index.html", counts=counts, playing=playing)


@app.get("/search")
def search():
    query = request.args.get("q", "").strip()
    page = max(request.args.get("page", 1, type=int), 1)
    results = {"games": [], "total": 0, "has_next": False}
    error = None
    if query:
        try:
            results = rawg.search_games(query, page, RESULTS_PER_PAGE)
        except rawg.RawgError as e:
            error = str(e)

    games = results["games"]
    skipped = (page - 1) * RESULTS_PER_PAGE  # results on earlier pages
    return render_template(
        "search.html",
        query=query,
        error=error,
        known=[game for game in games if game["libraries"] >= MIN_LIBRARIES],
        less_known=[game for game in games if game["libraries"] < MIN_LIBRARIES],
        page=page,
        has_next=results["has_next"],
        first=skipped + 1,
        last=skipped + len(games),
        total=results["total"],
    )


def get_other_platforms(game):
    """Return the platforms RAWG doesn't list for this game.

    RAWG's lists can be incomplete (Hotline Miami is missing PlayStation 3), so
    the add form offers these too.
    """
    listed = [p["rawg_id"] for p in game["platforms"]]
    try:
        return [p for p in rawg.get_platforms() if p["rawg_id"] not in listed]
    except rawg.RawgError:
        return []  # the form still works with the game's own platforms


@app.get("/games/<int:rawg_id>")
def game_details(rawg_id):
    try:
        game = rawg.get_game(rawg_id)
    except rawg.GameNotFound:
        abort(404)
    except rawg.RawgError as e:
        return render_template("game.html", game=None, error=str(e)), 502

    entries = get_db().execute("""
        SELECT e.status, p.rawg_id AS platform_rawg_id, p.name AS platform
        FROM collection_entries AS e
        JOIN games     AS g ON g.id = e.game_id
        JOIN platforms AS p ON p.id = e.platform_id
        WHERE g.rawg_id = ?
        ORDER BY p.name
    """, (rawg_id,)).fetchall()
    return render_template(
        "game.html",
        game=game,
        error=None,
        entries=entries,
        owned_platforms=[entry["platform_rawg_id"] for entry in entries],
        other_platforms=get_other_platforms(game),
    )


@app.post("/games/<int:rawg_id>/add")
def add_entry(rawg_id):
    """Save a game to the collection with the chosen platform and status."""
    details_page = url_for("game_details", rawg_id=rawg_id)

    # Get the game from RAWG again instead of trusting details sent by the browser.
    try:
        game = rawg.get_game(rawg_id)
    except rawg.GameNotFound:
        abort(404)
    except rawg.RawgError as e:
        flash(f"The game wasn't saved. {e}", "danger")
        return redirect(details_page)

    platform_rawg_id = request.form.get("platform", type=int)
    status = request.form.get("status")
    platforms = {p["rawg_id"]: p["name"] for p in game["platforms"] + get_other_platforms(game)}
    if platform_rawg_id not in platforms or status not in STATUSES:
        flash("Choose a platform and a status from the lists.", "warning")
        return redirect(details_page)
    platform = platforms[platform_rawg_id]

    db = get_db()
    try:
        with db:  # saves all three inserts, or none of them if one fails
            db.execute("""
                INSERT INTO games (rawg_id, slug, title, released, cover_url)
                VALUES (:rawg_id, :slug, :title, :released, :cover_url)
                ON CONFLICT (rawg_id) DO NOTHING
            """, {key: game[key] for key in ("rawg_id", "slug", "title", "released", "cover_url")})
            db.execute("""
                INSERT INTO platforms (rawg_id, name) VALUES (?, ?)
                ON CONFLICT (rawg_id) DO NOTHING
            """, (platform_rawg_id, platform))
            db.execute("""
                INSERT INTO collection_entries (game_id, platform_id, status)
                VALUES ((SELECT id FROM games WHERE rawg_id = ?),
                        (SELECT id FROM platforms WHERE rawg_id = ?),
                        ?)
            """, (rawg_id, platform_rawg_id, status))
    except sqlite3.IntegrityError:  # UNIQUE (game_id, platform_id)
        flash(f"You already have {game['title']} on {platform}.", "warning")
        return redirect(details_page)

    flash(f"Added {game['title']} on {platform} to your collection.", "success")
    return redirect(url_for("collection"))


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


def get_entry_or_404(entry_id):
    """Return one collection entry with its game title and platform name."""
    entry = get_db().execute("""
        SELECT e.id, e.game_id, g.title, p.name AS platform
        FROM collection_entries AS e
        JOIN games     AS g ON g.id = e.game_id
        JOIN platforms AS p ON p.id = e.platform_id
        WHERE e.id = ?
    """, (entry_id,)).fetchone()
    if entry is None:
        abort(404)
    return entry


@app.post("/entries/<int:entry_id>/status")
def update_status(entry_id):
    entry = get_entry_or_404(entry_id)
    status = request.form.get("status")
    if status not in STATUSES:
        abort(400)

    with get_db() as db:
        db.execute("UPDATE collection_entries SET status = ? WHERE id = ?", (status, entry_id))
    flash(f"{entry['title']} on {entry['platform']} is now \"{STATUSES[status]['label']}\".", "success")
    return redirect(url_for("collection"))


@app.post("/entries/<int:entry_id>/delete")
def delete_entry(entry_id):
    entry = get_entry_or_404(entry_id)
    with get_db() as db:
        db.execute("DELETE FROM collection_entries WHERE id = ?", (entry_id,))
        # Remove the game too, unless it's still saved on another platform.
        db.execute("""
            DELETE FROM games
            WHERE id = ? AND id NOT IN (SELECT game_id FROM collection_entries)
        """, (entry["game_id"],))
    flash(f"Removed {entry['title']} on {entry['platform']} from your collection.", "success")
    return redirect(url_for("collection"))


@app.get("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    app.run(debug=True)
