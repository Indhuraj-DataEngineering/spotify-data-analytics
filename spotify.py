import pandas as pd

# Load Spotify dataset
df = pd.read_csv("spotify-tracks-dataset.csv")

# Display first 5 rows
print(df.head())

# Display dataset information
print("\nDataset Information:")
print(df.info())

# Display number of rows and columns
print("\nDataset Shape:")
print(df.shape)

import pandas as pd

# Load dataset
df = pd.read_csv("spotify-tracks-dataset.csv")

# Check original dataset
print("Original Shape:", df.shape)

# Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Remove duplicate rows
df = df.drop_duplicates()

# Remove rows with missing important values
df = df.dropna(subset=["track_name", "artists"])

# Save cleaned dataset
df.to_csv("spotify_cleaned.csv", index=False)

# Display final information
print("\nCleaned Shape:", df.shape)
print("\nData cleaning completed successfully!")

print("\nDataset Columns:")
print(df.columns.tolist())

import mysql.connector
from dotenv import load_dotenv
import os

# Load MySQL credentials
load_dotenv()

# Connect to MySQL
try:
    connection = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        port=int(os.getenv("MYSQL_PORT")),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE")
    )

    if connection.is_connected():
        print("MySQL connection successful!")

    connection.close()

except mysql.connector.Error as error:
    print("MySQL connection failed:", error)

    import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

connection = mysql.connector.connect(
    host=os.getenv("MYSQL_HOST"),
    port=os.getenv("MYSQL_PORT"),
    user=os.getenv("MYSQL_USER"),
    password=os.getenv("MYSQL_PASSWORD"),
    database=os.getenv("MYSQL_DATABASE")
)

if connection.is_connected():
    print("MySQL connected successfully!")

connection.close()

import pandas as pd
import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

df = pd.read_csv("spotify_cleaned.csv")

columns = [
    "track_id", "artists", "album_name", "track_name",
    "popularity", "duration_ms", "explicit",
    "danceability", "energy", "track_genre"
]

df = df[columns]

rows = []
for row in df.itertuples(index=False, name=None):
    rows.append(tuple(
        None if pd.isna(v) else (v.item() if hasattr(v, "item") else v)
        for v in row
    ))

connection = mysql.connector.connect(
    host=os.getenv("MYSQL_HOST"),
    port=os.getenv("MYSQL_PORT"),
    user=os.getenv("MYSQL_USER"),
    password=os.getenv("MYSQL_PASSWORD"),
    database=os.getenv("MYSQL_DATABASE")
)

cursor = connection.cursor()

query = """
INSERT INTO spotify_tracks
(track_id, artists, album_name, track_name, popularity,
 duration_ms, explicit, danceability, energy, track_genre)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

cursor.executemany(query, rows)
connection.commit()

print("All Spotify records imported successfully!")
cursor.close()
connection.close()

