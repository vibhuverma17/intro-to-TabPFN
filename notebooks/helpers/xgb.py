"""XGBoost on the same rows as TabPFN, for 1_predict."""
import pandas as pd
from sklearn.model_selection import RandomizedSearchCV
from xgboost import XGBClassifier, XGBRegressor

from .data import SEED

GRID = {
    "n_estimators": [100, 200, 400, 800],
    "learning_rate": [0.01, 0.03, 0.1],
    "max_depth": [2, 3, 4, 6],
    "min_child_weight": [1, 5, 10],
    "subsample": [0.7, 1.0],
    "colsample_bytree": [0.7, 1.0],
}


def _for_xgboost(table):
    """XGBoost needs text marked as categories, and times as plain numbers."""
    table = table.copy()
    for name in table.select_dtypes(include="datetime"):
        table[name] = (table[name] - table[name].min()) / pd.Timedelta(hours=1)
    return table.astype({name: "category" for name in table.select_dtypes(exclude="number")})


def xgboost(X_train, y_train, X_test, classify=False, cv=5):
    """Predictions with default settings, and with the best of 30 settings. For classes, the probability of class 1."""
    both = _for_xgboost(pd.concat([X_train, X_test]))
    X_train, X_test = both.iloc[: len(X_train)], both.iloc[len(X_train) :]
    model = (XGBClassifier if classify else XGBRegressor)(enable_categorical=True, random_state=SEED)
    scoring = "neg_log_loss" if classify else "neg_mean_absolute_error"
    tuned = RandomizedSearchCV(model, GRID, n_iter=30, scoring=scoring, cv=cv, random_state=SEED, n_jobs=-1)

    predictions = {}
    for name, each in {"XGBoost": model, "XGBoost tuned": tuned}.items():
        each.fit(X_train, y_train)
        predictions[name] = each.predict_proba(X_test)[:, 1] if classify else each.predict(X_test)
    return predictions
