-- PlayLog database schema.
-- Please be careful, running this file deletes all existing data and recreates the tables.

DROP TABLE IF EXISTS collection_entries;
DROP TABLE IF EXISTS games;
DROP TABLE IF EXISTS platforms;

-- Platforms a game can be owned on (PC, PlayStation 5, ...). Names and IDs come from RAWG.
CREATE TABLE platforms (
    id      INTEGER PRIMARY KEY,
    rawg_id INTEGER NOT NULL UNIQUE,
    name    TEXT    NOT NULL
);

-- Games that appear in the collection. Details are copied from RAWG when a game
-- is saved, so the collection page never needs to call the API.
CREATE TABLE games (
    id        INTEGER PRIMARY KEY,
    rawg_id   INTEGER NOT NULL UNIQUE,
    slug      TEXT    NOT NULL,
    title     TEXT    NOT NULL,
    released  TEXT,             -- 'YYYY-MM-DD', or NULL if RAWG has no date
    cover_url TEXT              -- NULL if RAWG has no image (will display static/image/no-cover.svg)
);

-- One row for each game on each platform the user owns it on.
-- The same game can be saved for two platforms, but not twice for the same one.
CREATE TABLE collection_entries (
    id          INTEGER PRIMARY KEY,
    game_id     INTEGER NOT NULL REFERENCES games (id) ON DELETE CASCADE,
    platform_id INTEGER NOT NULL REFERENCES platforms (id),
    status      TEXT    NOT NULL DEFAULT 'want_to_play'
                CHECK (status IN ('want_to_play', 'playing', 'completed', 'dropped')),
    rating      INTEGER CHECK (rating BETWEEN 1 AND 10),  -- optional, 1 to 10
    notes       TEXT,                                      -- optional
    added_at    TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    UNIQUE (game_id, platform_id)
);
