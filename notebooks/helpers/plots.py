"""Charts for 1_predict, and the shared colors."""
import matplotlib.pyplot as plt
import numpy as np

NAVY, RED, GRAY = "#1B1464", "#B31B1B", "#8C897F"


def use_style():
    plt.rcParams.update({
        "figure.figsize": (9, 4.5), "figure.dpi": 110, "font.size": 12,
        "axes.grid": True, "grid.alpha": 0.3, "legend.frameon": False,
        "figure.constrained_layout.use": True,
    })


def actual_vs_predicted(actual, predicted, label):
    """One dot per row. A perfect model puts every dot on the dashed line."""
    actual, predicted = np.asarray(actual, float), np.asarray(predicted, float)
    ends = [min(actual.min(), predicted.min()), max(actual.max(), predicted.max())]
    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    ax.plot(ends, ends, "--", color=GRAY, label="perfect prediction")
    ax.scatter(actual, predicted, s=18, alpha=0.6, color=NAVY)
    ax.set(xlabel=f"actual {label}", ylabel=f"predicted {label}", aspect="equal")
    ax.legend()
    plt.show()


def quantile_bands(actual, low, median, high, label):
    """The predicted band for every row, sorted by the predicted median."""
    order = np.argsort(median)
    actual, low, median, high = (np.asarray(values)[order] for values in (actual, low, median, high))
    inside = (actual >= low) & (actual <= high)
    x = np.arange(len(actual))
    fig, ax = plt.subplots()
    ax.fill_between(x, low, high, color=NAVY, alpha=0.18, label="10th to 90th percentile")
    ax.plot(x, median, color=NAVY, label="predicted median")
    ax.scatter(x[inside], actual[inside], s=16, color=NAVY, label="actual, inside")
    ax.scatter(x[~inside], actual[~inside], s=24, color=RED, label="actual, outside")
    ax.set(xlabel="test rows, sorted by predicted median", ylabel=label)
    ax.legend()
    plt.show()


def price_history(history):
    fig, ax = plt.subplots()
    ax.plot(history["hour"], history["price_eur"], color=NAVY)
    ax.set(ylabel="price (€/MWh)", title="Hourly electricity prices follow a daily cycle")
    fig.autofmt_xdate()
    plt.show()


def price_forecast(history, future, forecasts, band=None, title=""):
    """The last three days of history, the real future, and one dashed line per forecast."""
    recent = history.tail(72)
    fig, ax = plt.subplots()
    ax.plot(recent["hour"], recent["price_eur"], color=GRAY, label="history")
    ax.plot(future["hour"], future["price_eur"], color="black", lw=2, label="actual")
    for (name, values), color in zip(forecasts.items(), (RED, NAVY)):
        ax.plot(future["hour"], values, "--", lw=2, color=color, label=name)
    if band is not None:
        ax.fill_between(future["hour"], *band, color=RED, alpha=0.15, label="10th to 90th percentile")
    ax.set(ylabel="price (€/MWh)", title=title)
    ax.legend()
    fig.autofmt_xdate()
    plt.show()
