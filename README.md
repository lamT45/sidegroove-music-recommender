# Sidegroove — Music recommendation studio

A hybrid recommender combining track metadata similarity with item co-listening similarity. The standalone studio supports up to five seed tracks, adjustable blending, diversity-aware ranking and per-result explanations.

## Run

Open `demo.html` directly. No server or dependencies are required.

## Reproduce

```bash
python train.py
python build.py
python -m unittest -v
```

The model computes cosine similarity on genre, mood, instrument, tempo and energy features, plus binary co-listening vectors. Recommendations average similarities across seeds and exclude selected tracks. A maximal marginal relevance step penalizes similarity to already ranked results.

The evaluation holds out the last item from each synthetic user's history. It reports recall at five, NDCG at five, catalog coverage and mean intra-list diversity for the hybrid and diversified rankings. The browser displays each result's content and co-listening scores and closest seed.

## Limitations

The catalog and listening histories are fictional. Scores are similarity values, not probabilities. The evaluation is illustrative and does not measure real listener satisfaction. No audio is included or played.
