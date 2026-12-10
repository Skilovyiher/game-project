import json
import os
import tempfile
import unittest

from game.results import GameResult, best_score, load_results, save_result, top_results


def make_result(player="Alex", score=100, **kwargs):
    data = dict(player=player, difficulty="hard", speed=1.0, score=score, attempt=1,
                lives=3, lives_left=0, level=2, asteroids_destroyed=10, duration=42.345)
    data.update(kwargs)
    return GameResult(**data)


class TestResults(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "results", "results.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_missing_file_gives_empty_list(self):
        self.assertEqual(load_results(self.path), [])

    def test_save_creates_folder_and_file(self):
        save_result(self.path, make_result())
        self.assertTrue(os.path.exists(self.path))

    def test_saved_fields(self):
        save_result(self.path, make_result())
        record = load_results(self.path)[0]
        for key in ("player", "date", "difficulty", "score", "attempt", "lives",
                    "level", "asteroids_destroyed", "duration"):
            self.assertIn(key, record)
        self.assertEqual(record["duration"], 42.3)

    def test_results_are_appended(self):
        save_result(self.path, make_result(score=1))
        save_result(self.path, make_result(score=2))
        self.assertEqual([r["score"] for r in load_results(self.path)], [1, 2])

    def test_cyrillic_name_is_readable(self):
        save_result(self.path, make_result(player="Максим"))
        with open(self.path, encoding="utf-8") as file:
            self.assertIn("Максим", file.read())

    def test_broken_file_is_backed_up(self):
        os.makedirs(os.path.dirname(self.path))
        with open(self.path, "w", encoding="utf-8") as file:
            file.write("{not json")
        self.assertEqual(load_results(self.path), [])
        self.assertTrue(os.path.exists(self.path + ".bak"))

    def test_non_list_json_ignored(self):
        os.makedirs(os.path.dirname(self.path))
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump({"score": 5}, file)
        self.assertEqual(load_results(self.path), [])

    def test_round_trip(self):
        result = make_result()
        self.assertEqual(GameResult.from_dict(result.to_dict()).score, result.score)

    def test_best_and_top(self):
        results = [make_result("A", 10).to_dict(), make_result("B", 50).to_dict(),
                   make_result("A", 30).to_dict()]
        self.assertEqual(best_score(results), 50)
        self.assertEqual(best_score(results, "A"), 30)
        self.assertEqual(best_score(results, "Nobody"), 0)
        self.assertEqual([r["score"] for r in top_results(results, 2)], [50, 30])


if __name__ == "__main__":
    unittest.main()
