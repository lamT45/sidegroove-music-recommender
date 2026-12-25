# Sidegroove — Music recommendation studio

A hybrid recommender combining track metadata similarity with item co-listening similarity. The standalone browser demo lets you choose a seed track and adjust the blend.

## Run

Open `demo.html` directly. No server or dependencies are required.

## Reproduce

```bash
python train.py
python build.py
python -m unittest -v
```

The model computes cosine similarity on genre, mood, instrument, tempo and energy features, plus binary co-listening vectors. Recommendations blend the two similarities and exclude the seed. The generated evaluation holds out the last item from each synthetic user's history and reports recall at five.

## Limitations

The catalog and listening histories are fictional. Scores are similarity values, not probabilities. The evaluation is illustrative and does not measure real listener satisfaction. No audio is included or played.
