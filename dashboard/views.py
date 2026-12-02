import csv
from collections import Counter
from functools import lru_cache
from pathlib import Path

from django.conf import settings
from django.shortcuts import render


@lru_cache(maxsize=1)
def _load_dashboard_data(dataset_path, modified_at):
    track_count = 0
    popularity_total = 0.0
    artist_counts = Counter()
    genre_counts = Counter()
    top_tracks = []
    genre_summaries = {}
    track_genres = {}
    track_genre_pairs = set()
    track_genre_pair_rows = 0

    with Path(dataset_path).open(encoding="utf-8-sig", newline="") as dataset_file:
        for track in csv.DictReader(dataset_file):
            track_count += 1
            popularity = float(track["popularity"])
            popularity_total += popularity
            artist_credit = track["artists"].strip()
            artists = tuple(
                dict.fromkeys(
                    artist.strip()
                    for artist in artist_credit.split(";")
                    if artist.strip()
                )
            )
            genre = track["track_genre"].strip()
            track_id = track["track_id"].strip()
            for artist in artists:
                artist_counts[artist] += 1
            if genre:
                genre_counts[genre] += 1
                genre_summary = genre_summaries.setdefault(
                    genre,
                    {
                        "track_count": 0,
                        "popularity_total": 0.0,
                        "artist_counts": Counter(),
                        "top_tracks": [],
                    },
                )
                genre_summary["track_count"] += 1
                genre_summary["popularity_total"] += popularity
                for artist in artists:
                    genre_summary["artist_counts"][artist] += 1
            if track_id and genre:
                track_genre_pair_rows += 1
                track_genre_pairs.add((track_id, genre))
                track_genres.setdefault(track_id, set()).add(genre)

            track_summary = {
                "name": track["track_name"],
                "artist": artist_credit or "Unknown artist",
                "genre": genre or "Unknown genre",
                "popularity": popularity,
            }
            top_tracks.append(track_summary)
            top_tracks.sort(key=lambda item: item["popularity"], reverse=True)
            del top_tracks[10:]
            if genre:
                genre_tracks = genre_summaries[genre]["top_tracks"]
                genre_tracks.append(track_summary)
                genre_tracks.sort(key=lambda item: item["popularity"], reverse=True)
                del genre_tracks[10:]

    def chart_items(counts):
        maximum = max(counts.values(), default=0)
        return [
            {
                "name": name,
                "count": count,
                "width": round(count / maximum * 100) if maximum else 0,
            }
            for name, count in counts.most_common(8)
        ]

    def dashboard_section(track_count, popularity_total, artists, genres, tracks, scope):
        top_artist, top_artist_count = artists.most_common(1)[0] if artists else ("No data", 0)
        top_genre, top_genre_count = genres.most_common(1)[0] if genres else ("No data", 0)
        return {
            "metrics": [
                {"label": "Tracks analyzed", "value": f"{track_count:,}", "detail": scope},
                {
                    "label": "Unique artists",
                    "value": f"{len(artists):,}",
                    "detail": "individual artist names",
                },
                {
                    "label": "Average popularity",
                    "value": f"{popularity_total / track_count:.1f}" if track_count else "0.0",
                    "detail": "out of 100",
                },
                {"label": "Top artist", "value": top_artist, "detail": f"{top_artist_count:,} track rows"},
                {"label": "Top genre", "value": top_genre, "detail": f"{top_genre_count:,} track rows"},
            ],
            "top_artists": chart_items(artists),
            "top_genres": chart_items(genres),
            "top_tracks": tracks,
        }

    overview = dashboard_section(
        track_count, popularity_total, artist_counts, genre_counts, top_tracks, "in the cleaned dataset"
    )
    by_genre = {
        genre: dashboard_section(
            summary["track_count"],
            summary["popularity_total"],
            summary["artist_counts"],
            Counter({genre: summary["track_count"]}),
            summary["top_tracks"],
            "in this genre",
        )
        for genre, summary in genre_summaries.items()
    }

    genre_sizes = list(genre_counts.values())
    genre_size_distribution = Counter(genre_sizes)
    common_genre_size, genres_at_common_size = (
        genre_size_distribution.most_common(1)[0] if genre_size_distribution else (0, 0)
    )
    data_quality = {
        "genre_count": len(genre_counts),
        "common_genre_size": common_genre_size,
        "genres_at_common_size": genres_at_common_size,
        "min_genre_size": min(genre_sizes, default=0),
        "max_genre_size": max(genre_sizes, default=0),
        "unique_track_ids": len(track_genres),
        "cross_genre_track_ids": sum(len(genres) > 1 for genres in track_genres.values()),
        "repeated_track_genre_rows": track_genre_pair_rows - len(track_genre_pairs),
    }

    return {
        "overview": overview,
        "by_genre": by_genre,
        "genres": sorted(genre_counts),
        "data_quality": data_quality,
    }


def home(request):
    dataset_path = settings.BASE_DIR / "spotify_cleaned.csv"
    dashboard_data = _load_dashboard_data(str(dataset_path), dataset_path.stat().st_mtime_ns)
    selected_genre = request.GET.get("genre", "")
    filter_error = ""
    if selected_genre and selected_genre not in dashboard_data["genres"]:
        filter_error = "That genre wasn't found. Showing tracks from all genres."
        selected_genre = ""

    selected_data = dashboard_data["by_genre"].get(selected_genre, dashboard_data["overview"])
    context = {
        **selected_data,
        "selected_genre": selected_genre,
        "filter_error": filter_error,
        "genres": dashboard_data["genres"],
        "filtered_tracks": selected_data["top_tracks"],
        "data_quality": dashboard_data["data_quality"],
    }
    return render(request, "dashboard/home.html", context)