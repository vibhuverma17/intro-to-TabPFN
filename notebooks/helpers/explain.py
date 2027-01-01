"""SHAP and partial dependence charts for 2_explain."""
import matplotlib.pyplot as plt
import numpy as np
import shap
from sklearn.inspection import PartialDependenceDisplay
from sklearn.model_selection import train_test_split

from .client import quiet
from .data import HEART_CODES, SEED
from .plots import NAVY


def make_explainer(model, X_train, y_train, background_rows=20):
    """A SHAP explainer that compares each patient with a small sample of training patients."""
    background, _ = train_test_split(X_train, train_size=background_rows, stratify=y_train, random_state=SEED)

    def risk(rows):
        return quiet(model.predict_proba, np.asarray(rows))[:, 1]

    return shap.PermutationExplainer(risk, background, seed=SEED)


def readable(name, value):
    """Turn a stored number into words: Sex 1 becomes 'male'."""
    return HEART_CODES[name].get(int(value), str(value)) if name in HEART_CODES else f"{value:g}"


def explain_patient(shap_values, index, patients, title, top=5):
    """Print the strongest reasons behind one prediction, then draw them."""
    row, patient = shap_values[index], patients.iloc[index]
    row.display_data = np.array([readable(name, value) for name, value in patient.items()], dtype=object)
    risk = row.values.sum() + row.base_values

    print(f"{title}: predicted risk {risk:.0%}, average {row.base_values:.0%}")
    for i in np.argsort(-np.abs(row.values))[:top]:
        direction = "raises" if row.values[i] > 0 else "lowers"
        print(f"  {patients.columns[i]:<18} {row.display_data[i]:<18} {direction} risk by {abs(row.values[i]) * 100:4.1f} points")

    shap.plots.waterfall(row, show=False)
    plt.gcf().set_size_inches(9, 5)
    plt.title(f"{title}: predicted risk {risk:.0%}")
    plt.show()


def importance_plot(shap_values):
    """One dot per patient and feature. Right means toward disease, red means a high value."""
    shap.plots.beeswarm(shap_values, max_display=shap_values.shape[1], show=False)
    plt.gcf().set_size_inches(9, 5.5)
    plt.show()


def strongest(shap_values, names, count=4):
    """The `names` with the largest average absolute SHAP value, strongest first."""
    average = np.abs(shap_values.values).mean(axis=0)
    order = [shap_values.feature_names[i] for i in np.argsort(-average)]
    return [name for name in order if name in names][:count]


def response_curves(model, X, names):
    """Average predicted risk as each feature sweeps across its range, on a shared scale."""
    columns = list(X.columns)
    fig, axes = plt.subplots(2, 2, figsize=(9, 5.5), sharey=True, layout="constrained")
    quiet(
        PartialDependenceDisplay.from_estimator, model, X.values, [columns.index(name) for name in names],
        feature_names=columns, grid_resolution=12, kind="average", method="brute",
        response_method="predict_proba", ax=axes.ravel()[: len(names)], line_kw={"color": NAVY},
    )
    for ax in axes.ravel():
        ax.set_ylabel("")
    fig.supylabel("average predicted risk")
    plt.show()
