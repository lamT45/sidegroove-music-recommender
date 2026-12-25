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


def recommend(model, history, weight=.65, diversity=0, limit=None):
    indices = [model["ids"].index(id) for id in set(history) if id in model["ids"]]
    if not indices:
        return []
    scores = []
    for i, id in enumerate(model["ids"]):
        if i in indices:
            continue
        content = sum(model["content"][i][j] for j in indices) / len(indices)
        collab = sum(model["collaborative"][i][j] for j in indices) / len(indices)
        nearest = max(indices, key=lambda j: model["content"][i][j])
        scores.append({"id": id, "score": weight*content+(1-weight)*collab,
                       "content": content, "collaborative": collab,
                       "nearest_seed": model["ids"][nearest]})
    scores.sort(key=lambda row: (-row["score"], row["id"]))
    if not diversity:
        return scores[:limit] if limit is not None else scores
    selected = []
    while scores and (limit is None or len(selected) < limit):
        def mmr(row):
            i = model["ids"].index(row["id"])
            redundancy = max((model["content"][i][model["ids"].index(s["id"])]
                              for s in selected), default=0)
            return (1-diversity)*row["score"] - diversity*redundancy
        best = min(scores, key=lambda row: (-mmr(row), -row["score"], row["id"]))
        selected.append(best)
        scores.remove(best)
    return selected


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
    def evaluate(diversity):
        hits = ndcg = intra = 0
        exposed = set()
        for h in histories:
            ranked = recommend(model, h[:-1], diversity=diversity, limit=5)
            ids = [r["id"] for r in ranked]
            exposed.update(ids)
            if h[-1] in ids:
                hits += 1
                ndcg += 1 / math.log2(ids.index(h[-1])+2)
            pairs = [model["content"][model["ids"].index(a)][model["ids"].index(b)]
                     for i, a in enumerate(ids) for b in ids[i+1:]]
            intra += 1 - sum(pairs)/len(pairs) if pairs else 0
        return {"recall_at_5": hits/len(histories), "ndcg_at_5": ndcg/len(histories),
                "catalog_coverage": len(exposed)/len(catalog),
                "mean_intra_list_diversity": intra/len(histories)}
    report = {"users": len(histories), "hybrid": evaluate(0), "diversified": evaluate(.25),
              "data": "Synthetic listening histories; last item held out per user"}
    (ROOT / "model.json").write_text(json.dumps(model, separators=(",", ":")))
    (ROOT / "evaluation.json").write_text(json.dumps(report, indent=2))
    (ROOT / "histories.json").write_text(json.dumps(train, indent=2))
    print(report)


if __name__ == "__main__":
    main()
