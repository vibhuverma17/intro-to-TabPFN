"""The tables for the notebooks, already split into train and test rows."""
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

DATA = Path(__file__).resolve().parents[2] / "data"
SEED = 42

HEART_NAMES = {
    "age": "Age",
    "sex": "Sex",
    "chest": "Chest pain type",
    "resting_blood_pressure": "Resting BP",
    "serum_cholestoral": "Cholesterol",
    "fasting_blood_sugar": "High fasting sugar",
    "resting_electrocardiographic_results": "Resting ECG",
    "maximum_heart_rate_achieved": "Max heart rate",
    "exercise_induced_angina": "Exercise angina",
    "oldpeak": "ST depression",
    "slope": "ST slope",
    "number_of_major_vessels": "Blocked vessels",
    "thal": "Thallium scan",
}

# What the number codes in the categorical columns mean.
HEART_CODES = {
    "Sex": {0: "female", 1: "male"},
    "Chest pain type": {1: "typical angina", 2: "atypical angina", 3: "non-anginal", 4: "asymptomatic"},
    "High fasting sugar": {0: "no", 1: "yes"},
    "Resting ECG": {0: "normal", 1: "ST-T abnormality", 2: "LV hypertrophy"},
    "Exercise angina": {0: "no", 1: "yes"},
    "ST slope": {1: "upsloping", 2: "flat", 3: "downsloping"},
    "Thallium scan": {3: "normal", 6: "fixed defect", 7: "reversible defect"},
}
CATEGORICAL = list(HEART_CODES)
CONTINUOUS = [name for name in HEART_NAMES.values() if name not in HEART_CODES]


def _load_heart(file, train_size, test_size):
    table = pd.read_csv(DATA / file).rename(columns=HEART_NAMES)
    table["Resting BP"] = table["Resting BP"].replace(0, float("nan"))      # 0 means "not measured"
    X, y = table.drop(columns="target"), table["target"]
    return train_test_split(X, y, train_size=train_size, test_size=test_size, stratify=y, random_state=SEED)


def load_heart():
    """920 patients from four hospitals, many with missing values: 700 train, 220 test."""
    return _load_heart("heart_disease_full.csv", 700, 220)


def load_heart_small():
    """270 patients with no missing values: 200 train, 70 test."""
    return _load_heart("heart_disease.csv", 200, 70)


def load_houses():
    """1,460 house sales in Ames, Iowa: 1,300 train, 160 test. The target is the price in dollars."""
    table = pd.read_csv(DATA / "house_prices.csv")
    X, y = table.drop(columns="Sale price"), table["Sale price"]
    return train_test_split(X, y, train_size=1300, test_size=160, random_state=SEED)


def load_electricity(horizon=48):
    """Hourly German electricity prices: everything before the last `horizon` hours, then those hours."""
    table = pd.read_csv(DATA / "electricity_prices.csv", parse_dates=["hour"])
    return table.iloc[:-horizon].reset_index(drop=True), table.iloc[-horizon:].reset_index(drop=True)
