import csv
import tempfile
from pathlib import Path

from django.test import TestCase, override_settings

from .views import _load_dashboard_data


class DashboardDataTests(TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.dataset_path = Path(self.temp_dir.name) / "spotify_cleaned.csv"
        with self.dataset_path.open("w", encoding="utf-8", newline="") as dataset_file:
            writer = csv.DictWriter(
                dataset_file,
                fieldnames=["track_id", "track_name", "artists", "track_genre", "popularity"],
            )
            writer.writeheader()
            writer.writerows(
                [
                    {
                        "track_id": "track-a",
                        "track_name": "A",
                        "artists": "Artist One;Artist Two",
                        "track_genre": "pop",
                        "popularity": 80,
                    },
                    {
                        "track_id": "track-b",
                        "track_name": "B",
                        "artists": "Artist Three",
                        "track_genre": "rock",
                        "popularity": 60,
                    },
                    {
                        "track_id": "track-c",
                        "track_name": "C",
                        "artists": "Artist One",
                        "track_genre": "pop",
                        "popularity": 70,
                    },
                    {
                        "track_id": "track-a",
                        "track_name": "A",
                        "artists": "Artist One;Artist Two",
                        "track_genre": "rock",
                        "popularity": 80,
                    },
                    {
                        "track_id": "track-a",
                        "track_name": "A",
                        "artists": "Artist One;Artist Two",
                        "track_genre": "pop",
                        "popularity": 80,
                    },
                ]
            )

    def tearDown(self):
        _load_dashboard_data.cache_clear()
        self.temp_dir.cleanup()

    def test_dashboard_summaries_are_aggregated_from_csv(self):
        result = _load_dashboard_data(str(self.dataset_path), self.dataset_path.stat().st_mtime_ns)

        overview = result["overview"]
        pop_data = result["by_genre"]["pop"]
        self.assertEqual(overview["metrics"][0]["value"], "5")
        self.assertEqual(overview["metrics"][1]["value"], "3")
        self.assertEqual(overview["metrics"][2]["value"], "74.0")
        self.assertEqual(overview["metrics"][3]["value"], "Artist One")
        self.assertEqual(overview["top_genres"][0], {"name": "pop", "count": 3, "width": 100})
        self.assertEqual(overview["top_artists"][0], {"name": "Artist One", "count": 4, "width": 100})
        self.assertEqual(overview["top_tracks"][0]["name"], "A")
        self.assertEqual(pop_data["metrics"][0]["value"], "3")
        self.assertEqual(pop_data["metrics"][1]["value"], "2")
        self.assertEqual(pop_data["metrics"][2]["value"], "76.7")
        self.assertEqual(pop_data["top_genres"], [{"name": "pop", "count": 3, "width": 100}])
        self.assertEqual(pop_data["top_artists"][0], {"name": "Artist One", "count": 3, "width": 100})
        self.assertEqual(
            result["data_quality"],
            {
                "genre_count": 2,
                "common_genre_size": 3,
                "genres_at_common_size": 1,
                "min_genre_size": 2,
                "max_genre_size": 3,
                "unique_track_ids": 3,
                "cross_genre_track_ids": 1,
                "repeated_track_genre_rows": 1,
            },
        )

    def test_homepage_filters_dashboard_by_genre(self):
        with override_settings(BASE_DIR=self.dataset_path.parent):
            response = self.client.get("/", {"genre": "pop"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["selected_genre"], "pop")
        self.assertCountEqual(
            [track["name"] for track in response.context["filtered_tracks"]],
            ["A", "C", "A"],
        )
        self.assertEqual(response.context["metrics"][0]["value"], "3")
        self.assertEqual(response.context["metrics"][1]["value"], "2")
        self.assertEqual(response.context["metrics"][2]["value"], "76.7")
        self.assertEqual([artist["name"] for artist in response.context["top_artists"]], ["Artist One", "Artist Two"])
        self.assertEqual(response.context["top_genres"], [{"name": "pop", "count": 3, "width": 100}])
        self.assertContains(response, "Filter by genre")
        self.assertContains(response, "Unique artists")
        self.assertContains(response, "Artists in pop ranked by track rows.")
        self.assertEqual(response.context["data_quality"]["cross_genre_track_ids"], 1)

    def test_unknown_genre_shows_feedback_and_all_tracks(self):
        with override_settings(BASE_DIR=self.dataset_path.parent):
            response = self.client.get("/", {"genre": "unknown"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "That genre wasn&#x27;t found")
        self.assertEqual(len(response.context["filtered_tracks"]), 5)
        self.assertEqual(response.context["metrics"][0]["value"], "5")
