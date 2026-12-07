-- Sample data so the collection isn't empty on first run.
-- IDs, dates, and covers come from RAWG.

INSERT INTO platforms (rawg_id, name)
VALUES (4,   'PC'),
       (7,   'Nintendo Switch'),
       (14,  'Xbox 360'),
       (16,  'PlayStation 3'),
       (187, 'PlayStation 5');

INSERT INTO games (rawg_id, slug, title, released, cover_url)
VALUES (3612, 'hotline-miami', 'Hotline Miami', '2012-10-22',
        'https://media.rawg.io/media/games/9fa/9fa63622543e5d4f6d99aa9d73b043de.jpg'),
       (28589, 'halo-3', 'Halo 3', '2007-09-25',
        'https://media.rawg.io/media/games/982/982ff61d574fed5e416cb1867b40d9b0.jpg'),
       (654, 'stardew-valley', 'Stardew Valley', '2016-02-25',
        'https://media.rawg.io/media/games/713/713269608dc8f2f40f5a670a14b2de94.jpg'),
       (996926, 'hello-kitty-island-adventure', 'Hello Kitty Island Adventure', NULL,
        'https://media.rawg.io/media/screenshots/5dd/5dd6c762ccc1539cb5ca991e9d7b1ff2.jpg'),
       (972995, 'grand-theft-aito-vi', 'Grand Theft Auto VI', '2026-11-19',  -- RAWG's slug has this typo
        'https://media.rawg.io/media/games/734/7342a1cd82c8997ec620084ae4c2e7e4.jpg');

-- Each row is a game's RAWG ID, a platform's RAWG ID, and a status.
-- Hotline Miami is owned on two platforms.
WITH samples (game, platform, status) AS (
    VALUES (3612,   4,   'playing'),
           (3612,   16,  'completed'),
           (28589,  14,  'completed'),
           (654,    4,   'dropped'),
           (996926, 7,   'playing'),
           (972995, 187, 'want_to_play')
)
INSERT INTO collection_entries (game_id, platform_id, status)
SELECT games.id, platforms.id, samples.status
FROM samples
JOIN games     ON games.rawg_id = samples.game
JOIN platforms ON platforms.rawg_id = samples.platform;
