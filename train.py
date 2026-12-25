"""Fit content and item co-listening similarities on a synthetic catalog."""
import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def cosine(a, b):
    den = math.sqrt(sum(x*x for x in a) * sum(x*x for x in b))
    return sum(x*y for x, y in zip(a, b)) / den if den else 0


def features(track):
    return {**{"genre:"+track["genre"]: 1.4, "mood:"+track["mood"]: 1.0,
               "instrument:"+track["instrument"]: .7},
            "tempo": track["tempo"]/160, "energy": track["energy"]}


def fit(catalog, histories):
    vectors = [features(t) for t in catalog]
    keys = sorted({k for v in vectors for k in v})
    content = [[cosine([a.get(k, 0) for k in keys], [b.get(k, 0) for k in keys])
                for b in vectors] for a in vectors]
    ids = [t["id"] for t in catalog]
    listeners = [[int(id in history) for history in histories] for id in ids]
    collab = [[cosine(a, b) for b in listeners] for a in listeners]
    return {"ids": ids, "content": content, "collaborative": collab}


def recommend(model, history, weight=.65):
    indices = [model["ids"].index(id) for id in set(history) if id in model["ids"]]
    if not indices:
        return []
    scores = []
    for i, id in enumerate(model["ids"]):
        if i in indices:
            continue
        content = sum(model["content"][i][j] for j in indices) / len(indices)
        collab = sum(model["collaborative"][i][j] for j in indices) / len(indices)
        scores.append({"id": id, "score": weight*content+(1-weight)*collab,
                       "content": content, "collaborative": collab})
    return sorted(scores, key=lambda row: (-row["score"], row["id"]))


def main():
    catalog = json.loads((ROOT / "catalog.json").read_text())
    rng = random.Random(42)
    groups = [[t["id"] for t in catalog if t["genre"] == genre]
              for genre in sorted({t["genre"] for t in catalog})]
    histories = []
    for group in groups:
        for _ in range(24):
            chosen = rng.sample(group, min(3, len(group)))
            if rng.random() < .3:
                chosen.append(rng.choice([t["id"] for t in catalog if t["id"] not in chosen]))
            histories.append(chosen)
    train = [h[:-1] for h in histories]
    model = fit(catalog, train)
    hits = sum(h[-1] in [r["id"] for r in recommend(model, h[:-1])[:5]] for h in histories)
    report = {"users": len(histories), "recall_at_5": hits/len(histories),
              "data": "Synthetic listening histories; last item held out per user"}
    (ROOT / "model.json").write_text(json.dumps(model, separators=(",", ":")))
    (ROOT / "evaluation.json").write_text(json.dumps(report, indent=2))
    (ROOT / "histories.json").write_text(json.dumps(train, indent=2))
    print(report)


if __name__ == "__main__":
    main()
