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
                fieldnames=["track_name", "artists", "track_genre", "popularity"],
            )
            writer.writeheader()
            writer.writerows(
                [
                    {"track_name": "A", "artists": "Artist One", "track_genre": "pop", "popularity": 80},
                    {"track_name": "B", "artists": "Artist Two", "track_genre": "rock", "popularity": 60},
                    {"track_name": "C", "artists": "Artist One", "track_genre": "pop", "popularity": 70},
                ]
            )

    def tearDown(self):
        _load_dashboard_data.cache_clear()
        self.temp_dir.cleanup()

    def test_dashboard_summaries_are_aggregated_from_csv(self):
        result = _load_dashboard_data(str(self.dataset_path), self.dataset_path.stat().st_mtime_ns)

        overview = result["overview"]
        pop_data = result["by_genre"]["pop"]
        self.assertEqual(overview["metrics"][0]["value"], "3")
        self.assertEqual(overview["metrics"][1]["value"], "70.0")
        self.assertEqual(overview["metrics"][2]["value"], "Artist One")
        self.assertEqual(overview["top_genres"][0], {"name": "pop", "count": 2, "width": 100})
        self.assertEqual(overview["top_artists"][0], {"name": "Artist One", "count": 2, "width": 100})
        self.assertEqual(overview["top_tracks"][0]["name"], "A")
        self.assertEqual(pop_data["metrics"][0]["value"], "2")
        self.assertEqual(pop_data["metrics"][1]["value"], "75.0")
        self.assertEqual(pop_data["top_genres"], [{"name": "pop", "count": 2, "width": 100}])
        self.assertEqual(pop_data["top_artists"][0]["name"], "Artist One")

    def test_homepage_filters_dashboard_by_genre(self):
        with override_settings(BASE_DIR=self.dataset_path.parent):
            response = self.client.get("/", {"genre": "pop"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["selected_genre"], "pop")
        self.assertEqual([track["name"] for track in response.context["filtered_tracks"]], ["A", "C"])
        self.assertEqual(response.context["metrics"][0]["value"], "2")
        self.assertEqual(response.context["metrics"][1]["value"], "75.0")
        self.assertEqual([artist["name"] for artist in response.context["top_artists"]], ["Artist One"])
        self.assertEqual([genre["name"] for genre in response.context["top_genres"]], ["pop"])
        self.assertContains(response, "Filter by genre")

    def test_unknown_genre_shows_feedback_and_all_tracks(self):
        with override_settings(BASE_DIR=self.dataset_path.parent):
            response = self.client.get("/", {"genre": "unknown"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "That genre wasn&#x27;t found")
        self.assertEqual(len(response.context["filtered_tracks"]), 3)
        self.assertEqual(response.context["metrics"][0]["value"], "3")
