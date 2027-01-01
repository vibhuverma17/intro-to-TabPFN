"""Test tables, scores and charts for 4_build_tiny_tabpfn. The prior, model and training loop are in the notebook."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
from matplotlib.colors import LinearSegmentedColormap
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

from .plots import NAVY, RED

COLORS = LinearSegmentedColormap.from_list("risk", [NAVY, "#9C98C4", "white", "#DD9A96", RED])

DEVICE = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"

# Three test boundaries: a + b*x + size * sin(speed*x + shift)
BOUNDARIES = {
    "line": dict(a=0.0, b=-0.3, size=0.0, speed=0.0, shift=0.0),
    "sine wave": dict(a=1.0, b=0.3, size=1.5, speed=2.0, shift=0.0),
    "line + fast wave": dict(a=-1.0, b=0.5, size=1.0, speed=4.0, shift=1.0),
}


def boundary(x, a, b, size, speed, shift):
    return a + b * x + size * np.sin(speed * x + shift)


def make_test_tables(labeled=40, new=200, noise=0.1, seed=42):
    """One table per boundary. Class 1 is above it, class 0 below."""
    rng = np.random.RandomState(seed)
    tables = {}
    for name, shape in BOUNDARIES.items():
        x1 = rng.uniform(-2, 2, labeled + new)
        x2 = boundary(x1, **shape) + rng.randn(labeled + new)
        y = (x2 + noise * rng.randn(labeled + new) > boundary(x1, **shape)).astype(int)
        tables[name] = train_test_split(
            np.stack([x1, x2], axis=1), y, train_size=labeled, test_size=new, random_state=seed, stratify=y
        )
    return tables


TEST_TABLES = make_test_tables()


@torch.no_grad()
def predict(model, X_train, y_train, X_new):
    """One forward pass on one table. Returns the probability of class 1 for every new row."""
    X_train, y_train, X_new = (
        torch.tensor(values, dtype=torch.float32, device=DEVICE)[None] for values in (X_train, y_train, X_new)
    )
    return model(X_train, y_train, X_new)[0].softmax(-1)[:, 1].cpu().numpy()


def accuracies(predict_fn):
    return {
        name: ((predict_fn(X_train, y_train, X_new) > 0.5) == y_new).mean()
        for name, (X_train, X_new, y_train, y_new) in TEST_TABLES.items()
    }


def mean_accuracy(model):
    return float(np.mean(list(accuracies(lambda *table: predict(model, *table)).values())))


def compare(models):
    """Accuracy of each tiny model, next to classical models fitted on the same 40 points."""
    classical = {
        "logistic regression": LogisticRegression(),
        "random forest": RandomForestClassifier(random_state=0),
        "XGBoost": XGBClassifier(random_state=0),
    }
    rows = {name: accuracies(lambda *table, m=model: predict(m, *table)) for name, model in models.items()}
    for name, model in classical.items():
        rows[name] = accuracies(lambda X, y, X_new, m=model: m.fit(X, y).predict_proba(X_new)[:, 1])
    table = pd.DataFrame(rows).T
    table["mean"] = table.mean(axis=1)
    return table.round(3)


def draw_points(ax, X, y, size=24):
    ax.scatter(*X[y == 1].T, s=size, color=RED, edgecolor="white", linewidth=0.6, label="class 1")
    ax.scatter(*X[y == 0].T, s=size, color=NAVY, marker="X", edgecolor="white", linewidth=0.6, label="class 0")


def plot_tables(X, y, curve):
    """The synthetic tables from one call to the prior, with their true boundaries."""
    fig, axes = plt.subplots(1, len(X), figsize=(3 * len(X), 3), layout="constrained")
    grid = torch.linspace(X[..., 0].min(), X[..., 0].max(), 300)[None]
    for i, (ax, line) in enumerate(zip(axes, curve(grid))):
        inside = (grid[0] >= X[i, :, 0].min()) & (grid[0] <= X[i, :, 0].max())
        ax.plot(grid[0, inside], line[inside], "--", color="black", lw=1)
        draw_points(ax, X[i].numpy(), y[i].numpy(), size=18)
        ax.set(title=f"table {i + 1}", xticks=[], yticks=[])
    plt.show()


def plot_predictions(model, resolution=150):
    """Predicted probability everywhere, for the three test tables. White means unsure."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), layout="constrained")
    for ax, (name, (X_train, X_new, y_train, _)) in zip(axes, TEST_TABLES.items()):
        heights = np.concatenate([X_train, X_new])[:, 1]
        x1 = np.linspace(-2, 2, resolution)
        x2 = np.linspace(heights.min() - 0.5, heights.max() + 0.5, resolution)
        grid = np.stack([values.ravel() for values in np.meshgrid(x1, x2)], axis=1)
        risk = predict(model, X_train, y_train, grid).reshape(resolution, resolution)
        image = ax.pcolormesh(x1, x2, risk, cmap=COLORS, vmin=0, vmax=1)
        ax.plot(x1, boundary(x1, **BOUNDARIES[name]), "--", color="black", lw=1.2, label="true boundary")
        draw_points(ax, X_train, y_train)
        ax.set(title=name, xlabel="x1")
    axes[0].set_ylabel("x2")
    fig.colorbar(image, ax=axes, label="probability of class 1")
    plt.show()
