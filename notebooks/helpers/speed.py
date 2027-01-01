"""Time a cached and an uncached model on the same requests, for 3_cache."""
import numpy as np
import pandas as pd

from .client import quiet, timed
from .data import SEED


def benchmark(models, X, requests=20, rows=1000):
    """Send the same batches to every model. Returns one line per model and request, in milliseconds."""
    rng = np.random.default_rng(SEED)
    batches = [X[rng.choice(len(X), rows, replace=False)] for _ in range(requests)]
    for model in models.values():
        quiet(model.predict_proba, batches[0])      # warm-up, not counted

    records = []
    for i, batch in enumerate(batches):
        order = list(models) if i % 2 == 0 else list(models)[::-1]      # alternate, so network swings are shared
        for name in order:
            _, seconds = timed(models[name].predict_proba, batch)
            server = (models[name].last_predict_timings or {}).get("predict_s") or np.nan
            records.append({"model": name, "server (ms)": 1000 * server, "whole request (ms)": 1000 * seconds})
    return pd.DataFrame(records)


def latency_table(timings):
    """Median times, and how many times faster the last model is than the first."""
    table = timings.groupby("model", sort=False).median()
    table.loc["speedup"] = table.iloc[0] / table.iloc[-1]
    return table.round(1)
