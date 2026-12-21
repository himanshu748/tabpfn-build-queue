"""Run from the prepared NestedRel checkout. Send data only on explicit opt-in."""
import argparse
from pathlib import Path
import tempfile
import numpy as np


def evaluate(y, score, capacity=380):
    if not len(y) or len(y) != len(score) or not np.isfinite(score).all():
        raise ValueError("Require aligned and complete predictions")
    if capacity < 0:
        raise ValueError("Negative capacity")
    selected = np.argsort(-score, kind="stable")[:capacity]
    hits = int(y[selected].sum())
    return dict(selected=len(selected), hits=hits, wasted=len(selected)-hits,
                missed=int(y.sum())-hits, threshold_demand=int((score >= .5).sum()))


def predict(path, cache):
    import pandas as pd
    from tabpfn_rel import PredictiveContext, PredictiveQuery
    ctx = PredictiveContext.from_yaml(str(path), data_dir="data/gharchive")
    labels = ctx.compute_test_labels(data_end_timestamp="2024-01-02 05:59:59")
    model = ctx.fit("tabpfn-rel-client-latest", n_trials=0, cache_dir=str(cache))
    batches = [model.predict(PredictiveQuery(entities=ids, at_timestamp=t))
               for t, ids in ctx.group_test_entities(labels)]
    keys = [ctx.task.time_col, ctx.task.entity_col]
    target = ctx.task.target_col
    scored = labels.merge(pd.concat(batches, ignore_index=True), on=keys,
                          how="left", validate="one_to_one").set_index(keys).sort_index()
    return scored[target], scored[target+"_pred"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-hosted-nested", action="store_true")
    parser.add_argument("--capacity", type=int, default=380)
    args = parser.parse_args()
    if not args.allow_hosted_nested:
        y = np.array([1,0,1,0])
        scores = np.array([.7,.6,.5,.1])
        result = evaluate(y, scores, 2)
        assert result["hits"] == 1
        print("Synthetic check passed", result)
        raise SystemExit
    task = Path("tasks/repo_push_30m.yaml")
    with tempfile.TemporaryDirectory() as tmp:
        labels, scores = predict(task, Path(tmp)/"nested")
        print(evaluate(labels.to_numpy(), scores.to_numpy(), args.capacity))
