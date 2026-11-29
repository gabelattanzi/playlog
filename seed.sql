-- Sample data so the collection isn't empty on first run.

INSERT INTO platforms (rawg_id, name)
VALUES (4, 'PC');

INSERT INTO games (rawg_id, slug, title, released, cover_url)
VALUES (3612, 'hotline-miami', 'Hotline Miami', '2012-10-22',
        'https://media.rawg.io/media/games/9fa/9fa63622543e5d4f6d99aa9d73b043de.jpg');

INSERT INTO collection_entries (game_id, platform_id, status)
VALUES ((SELECT id FROM games WHERE rawg_id = 3612),
        (SELECT id FROM platforms WHERE rawg_id = 4),
        'playing');
