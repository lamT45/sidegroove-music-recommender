import unittest
from train import cosine, fit, recommend


class RecommenderTests(unittest.TestCase):
    def test_cosine(self):
        self.assertEqual(cosine([0, 0], [1, 0]), 0)
        self.assertAlmostEqual(cosine([1, 0], [1, 0]), 1)

    def test_seed_excluded(self):
        catalog = [
            dict(id="a", genre="Jazz", mood="Warm", instrument="Piano", tempo=80, energy=.2),
            dict(id="b", genre="Jazz", mood="Warm", instrument="Piano", tempo=85, energy=.3),
        ]
        model = fit(catalog, [["a", "b"]])
        self.assertEqual([r["id"] for r in recommend(model, ["a"])], ["b"])
        self.assertEqual(recommend(model, ["unknown"]), [])
