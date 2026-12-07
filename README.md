# PlayLog

A personal video game collection tracker. Search for games by title, save them
to your collection with the platform you own them on, and track whether you
want to play, are playing, have completed, or have dropped each one.

Built with Flask, SQLite, Jinja, Bootstrap, JavaScript, and the
[RAWG Video Games Database API](https://rawg.io/apidocs).

CSC235 final project by Gabe Lattanzi.

## Video walkthrough

[Watch the PlayLog walkthrough](https://youtu.be/FyhyFach6Kw)

## Setup

You need Python 3.10 or newer and an internet connection. Open a terminal in
this folder, then:

1. Create a virtual environment and install the requirements.

   Windows (PowerShell):

   ```
   py -m venv venv
   venv\Scripts\python -m pip install -r requirements.txt
   ```

   macOS or Linux:

   ```
   python3 -m venv venv
   venv/bin/python -m pip install -r requirements.txt
   ```

2. Add a RAWG API key. If this folder already has a `.env` file, skip this step.

   - Get a free key at <https://rawg.io/apidocs>.
   - Copy `.env.example` to a new file named `.env`.
   - Put the key after `RAWG_API_KEY=`.

   Without a key, the home and collection pages still work, but searching and
   game details show an error message.

3. Start the app.

   Windows: `venv\Scripts\python app.py`

   macOS or Linux: `venv/bin/python app.py`

4. Open <http://127.0.0.1:5000>. Press Ctrl+C in the terminal to stop the app.

   If it says port 5000 is in use (common on Macs), start it on another port and
   open <http://127.0.0.1:5001> instead:

   Windows: `venv\Scripts\flask --app app run --port 5001`

   macOS or Linux: `venv/bin/flask --app app run --port 5001`

## Pages

- **Home:** quick search, a count for each status, and the games being played now
- **Search:** results from RAWG, 20 per page, with less-known games behind a button
- **Game details:** information about a game and the form to add it to the collection
- **Collection:** every saved game, with filters, status changes, and removal
- **About:** what PlayLog is for and how to use it

## Database

`playlog.db` is a SQLite database with three related tables:

- `games`: games in the collection, with details copied from RAWG
- `platforms`: platforms those games are owned on
- `collection_entries`: one row per game per platform, with its status. `game_id`
  and `platform_id` are foreign keys to the other two tables.

The same game can be saved on two platforms, but not twice on the same one.

It comes with a few sample games. To erase everything and start over with the
samples, run `venv\Scripts\flask --app app init-db` (Windows) or
`venv/bin/flask --app app init-db` (macOS or Linux).

## Files

- `app.py`: the pages and forms
- `rawg.py`: requests to the RAWG API
- `database.py`: the database connection and the `init-db` command
- `schema.sql`, `seed.sql`: the tables and the sample games
- `templates/`, `static/`: HTML, CSS, JavaScript, and images

Game data and images come from [RAWG](https://rawg.io).
