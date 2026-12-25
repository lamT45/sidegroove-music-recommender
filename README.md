# Sidegroove — Music recommendation studio

Listen to ten traditional Irish tunes with synthesized performances of the printed melodies. Sidegroove combines track metadata similarity and simulated co-listening patterns, supports up to five seed tracks, and offers diversity-aware ranking and explanations.

## Run

Open `demo.html` directly. Audio is embedded and works offline. Use the preview buttons or the audio controls to listen.

## Reproduce

```bash
python train.py
python build.py
python -m unittest -v
node test_demo.cjs
```

These steps use the included catalog, audio and standard Python library. To regenerate the synthesized performances, install `numpy`, `music21` and FFmpeg with MP3 encoding support, then run `python render_audio.py` before training and building.

## Music source

The melodies come from the public-domain 1903 edition of *O’Neill’s Music of Ireland*, collected and edited by Francis O’Neill, arranged by James O’Neill, Chicago, Lyon & Healy. [Historical score scan](https://archive.org/details/oneills-1850) · [IMSLP edition record](https://imslp.org/wiki/Music_of_Ireland_(O%27Neill,_Francis)).

The renderer uses the music21 O’Neill corpus as a machine-readable aid for the historical melodies. Audio is newly synthesized, unaccompanied and played through once without repeats. Tempos and timbres are editorial choices. No commercial recordings are included.

## Ranking

The model computes cosine similarity on genre, mood, instrument, tempo and energy features, plus binary co-listening vectors. Recommendations average similarities across seeds and exclude selected tracks. Maximal marginal relevance penalizes similarity to already ranked results.

The evaluation holds out the last item from each synthetic listener's history and reports recall at five, NDCG at five, catalog coverage and mean intra-list diversity. Listening histories and descriptive tags are simulated. These metrics do not measure real listener satisfaction.
