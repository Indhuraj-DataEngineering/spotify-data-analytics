
import os
import pandas as pd
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

CSV_FILE = "spotify_cleaned.csv"
REQUIRED_COLUMNS = [
    "track_id", "artists", "album_name", "track_name", "popularity",
    "duration_ms", "explicit", "danceability", "energy", "track_genre"
]

# Load the cleaned dataset
_df = pd.read_csv(CSV_FILE)
_df = _df[REQUIRED_COLUMNS]
_df = _df.where(pd.notna(_df), None)
rows = [tuple(row) for row in _df.itertuples(index=False, name=None)]

connection = mysql.connector.connect(
    host=os.getenv("MYSQL_HOST", "localhost"),
    port=int(os.getenv("MYSQL_PORT", "3306")),
    user=os.getenv("MYSQL_USER"),
    password=os.getenv("MYSQL_PASSWORD"),
    database=os.getenv("MYSQL_DATABASE", "spotify_db")
)

try:
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM spotify_tracks")
    existing = cursor.fetchone()[0]
    if existing:
        raise RuntimeError(
            f"spotify_tracks already contains {existing} rows. Import stopped to prevent duplicates. "
            "Only if you intentionally want to reload, empty the table once, then rerun."
        )

    sql = """INSERT INTO spotify_tracks
    (track_id, artists, album_name, track_name, popularity, duration_ms,
     explicit, danceability, energy, track_genre)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""

    batch_size = 2000
    for start in range(0, len(rows), batch_size):
        cursor.executemany(sql, rows[start:start + batch_size])
        connection.commit()
        print(f"Imported {min(start + batch_size, len(rows)):,} / {len(rows):,} rows")

    cursor.execute("SELECT COUNT(*) FROM spotify_tracks")
    total = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(DISTINCT track_id) FROM spotify_tracks")
    unique_ids = cursor.fetchone()[0]
    print("\nIMPORT SUCCESS")
    print(f"Total records in MySQL: {total:,}")
    print(f"Unique track IDs: {unique_ids:,}")
finally:
    cursor.close()
    connection.close()
