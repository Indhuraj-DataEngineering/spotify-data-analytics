CREATE DATABASE spotify_db;

USE spotify_db;

SHOW DATABASES;

USE spotify_db;

CREATE TABLE spotify_tracks (
    track_id VARCHAR(50),
    artists TEXT,
    album_name TEXT,
    track_name TEXT,
    popularity INT,
    duration_ms INT,
    explicit BOOLEAN,
    danceability FLOAT,
    energy FLOAT,
    track_genre VARCHAR(100)
);

SHOW TABLES;

DESCRIBE spotify_tracks;

USE spotify_db;

SELECT * FROM spotify_tracks;

USE spotify_db;

SELECT COUNT(*) AS total_tracks
FROM spotify_tracks;

SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT track_id) AS unique_track_ids
FROM spotify_tracks;

SELECT track_id, track_name, COUNT(*) AS copies
FROM spotify_tracks
GROUP BY track_id, track_name
HAVING COUNT(*) > 1
LIMIT 10;

SELECT
    track_id,
    track_name,
    track_genre,
    COUNT(*) AS copies
FROM spotify_tracks
GROUP BY track_id, track_name, track_genre
HAVING COUNT(*) > 1
LIMIT 10;

USE spotify_db;

TRUNCATE TABLE spotify_tracks;

USE spotify_db;

-- Step 1: Clear existing records
TRUNCATE TABLE spotify_tracks;

-- Step 2: Check that the table is empty
SELECT COUNT(*) AS total_records
FROM spotify_tracks;

USE spotify_db;

SELECT COUNT(*) AS total_records
FROM spotify_tracks;

SELECT
    COUNT(DISTINCT track_id) AS unique_tracks
FROM spotify_tracks;


USE spotify_db;



----------

USE spotify_db;

-- 1. View all records
SELECT * FROM spotify_tracks;

-- 2. Total records
SELECT COUNT(*) AS total_records
FROM spotify_tracks;

-- 3. Unique track IDs
SELECT COUNT(DISTINCT track_id) AS unique_tracks
FROM spotify_tracks;

-- 4. Check missing values
SELECT
    SUM(track_name IS NULL) AS missing_track_names,
    SUM(artists IS NULL) AS missing_artists,
    SUM(track_genre IS NULL) AS missing_genres
FROM spotify_tracks;

-- 5. Top 10 most popular songs
SELECT track_name, artists, popularity, track_genre
FROM spotify_tracks
ORDER BY popularity DESC
LIMIT 10;

-- 6. Top 10 least popular songs
SELECT track_name, artists, popularity
FROM spotify_tracks
ORDER BY popularity ASC
LIMIT 10;

-- 7. Songs with popularity above 80
SELECT track_name, artists, popularity
FROM spotify_tracks
WHERE popularity > 80
ORDER BY popularity DESC;

-- 8. Total tracks in each genre
SELECT track_genre, COUNT(*) AS total_tracks
FROM spotify_tracks
GROUP BY track_genre
ORDER BY total_tracks DESC;

-- 9. Average popularity by genre
SELECT track_genre,
       ROUND(AVG(popularity), 2) AS avg_popularity
FROM spotify_tracks
GROUP BY track_genre
ORDER BY avg_popularity DESC;

-- 10. Most popular genre by average popularity
SELECT track_genre,
       ROUND(AVG(popularity), 2) AS avg_popularity
FROM spotify_tracks
GROUP BY track_genre
ORDER BY avg_popularity DESC
LIMIT 1;

-- 11. Top 10 artists by number of tracks
SELECT artists, COUNT(*) AS total_tracks
FROM spotify_tracks
GROUP BY artists
ORDER BY total_tracks DESC
LIMIT 10;

-- 12. Artists with average popularity above 50
SELECT artists,
       ROUND(AVG(popularity), 2) AS avg_popularity
FROM spotify_tracks
GROUP BY artists
HAVING AVG(popularity) > 50
ORDER BY avg_popularity DESC;

-- 13. Average danceability and energy
SELECT
    ROUND(AVG(danceability), 2) AS avg_danceability,
    ROUND(AVG(energy), 2) AS avg_energy
FROM spotify_tracks;

-- 14. Top 10 most energetic songs
SELECT track_name, artists, energy
FROM spotify_tracks
ORDER BY energy DESC
LIMIT 10;

-- 15. Top 10 most danceable songs
SELECT track_name, artists, danceability
FROM spotify_tracks
ORDER BY danceability DESC
LIMIT 10;

-- 16. Explicit vs non-explicit tracks
SELECT explicit, COUNT(*) AS total_tracks
FROM spotify_tracks
GROUP BY explicit;

-- 17. Average popularity by explicit status
SELECT explicit,
       ROUND(AVG(popularity), 2) AS avg_popularity
FROM spotify_tracks
GROUP BY explicit;

-- 18. Top 10 longest songs
SELECT track_name, artists,
       ROUND(duration_ms / 60000, 2) AS duration_minutes
FROM spotify_tracks
ORDER BY duration_ms DESC
LIMIT 10;

-- 19. Average song duration
SELECT ROUND(AVG(duration_ms) / 60000, 2)
       AS avg_duration_minutes
FROM spotify_tracks;

-- 20. Popularity categories
SELECT
    CASE
        WHEN popularity >= 80 THEN 'High Popularity'
        WHEN popularity >= 50 THEN 'Medium Popularity'
        ELSE 'Low Popularity'
    END AS popularity_category,
    COUNT(*) AS total_tracks
FROM spotify_tracks
GROUP BY popularity_category;

-- 21. Average energy by genre
SELECT track_genre,
       ROUND(AVG(energy), 2) AS avg_energy
FROM spotify_tracks
GROUP BY track_genre
ORDER BY avg_energy DESC;

-- 22. Average danceability by genre
SELECT track_genre,
       ROUND(AVG(danceability), 2) AS avg_danceability
FROM spotify_tracks
GROUP BY track_genre
ORDER BY avg_danceability DESC;

SELECT
    track_name,
    artists,
    popularity,
    track_genre
FROM spotify_tracks
ORDER BY popularity DESC
LIMIT 10;