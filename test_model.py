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

    def test_diversity_respects_limit_and_excludes_all_seeds(self):
        import json
        from train import ROOT
        model = json.loads((ROOT / "model.json").read_text())
        seeds = model["ids"][:2]
        ranked = recommend(model, seeds, diversity=.4, limit=5)
        self.assertEqual(len(ranked), 5)
        self.assertFalse(set(seeds) & {r["id"] for r in ranked})
        self.assertTrue(all(r["nearest_seed"] in seeds for r in ranked))
        self.assertEqual(ranked, recommend(model, seeds, diversity=.4, limit=5))
