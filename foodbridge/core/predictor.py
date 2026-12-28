"""Surplus prediction for a canteen / mess, using a Random Forest.

The training data is SYNTHETIC (generated below) because no open canteen-level
dataset ships with this prototype. Replace `generate_data` with real records.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

FEATURES = ["day_of_week", "registered", "is_holiday_eve", "is_rainy", "is_exam_week", "special_menu"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def generate_data(n=1500, seed=42):
    rng = np.random.default_rng(seed)
    df = pd.DataFrame({
        "day_of_week": rng.integers(0, 7, n),
        "registered": rng.integers(100, 601, n),
        "is_holiday_eve": rng.binomial(1, 0.10, n),
        "is_rainy": rng.binomial(1, 0.25, n),
        "is_exam_week": rng.binomial(1, 0.15, n),
        "special_menu": rng.binomial(1, 0.20, n),
    })
    day_effect = np.array([0.02, 0.03, 0.02, 0.0, -0.06, -0.14, -0.18])
    turnout = (0.82 + day_effect[df.day_of_week] - 0.20 * df.is_holiday_eve
               + 0.04 * df.is_rainy + 0.05 * df.is_exam_week + 0.09 * df.special_menu
               + rng.normal(0, 0.03, n))
    df["meals_eaten"] = np.round(df.registered * np.clip(turnout, 0.2, 1.0)).astype(int)
    return df


class SurplusPredictor:
    def __init__(self):
        df = generate_data()
        train, test = train_test_split(df, test_size=0.2, random_state=1)
        self.model = RandomForestRegressor(n_estimators=200, min_samples_leaf=3, random_state=1)
        # Predict the turnout ratio, then scale by head-count.
        self.model.fit(train[FEATURES], train.meals_eaten / train.registered)
        pred = self.model.predict(test[FEATURES]) * test.registered
        average_ratio = (train.meals_eaten / train.registered).mean()
        self.metrics = {
            "model_mae": round(float(mean_absolute_error(test.meals_eaten, pred)), 1),
            "baseline_mae": round(float(mean_absolute_error(test.meals_eaten, test.registered * average_ratio)), 1),
            "train_rows": len(train), "test_rows": len(test),
        }

    def predict(self, planned_meals, **features):
        row = pd.DataFrame([{k: int(features[k]) for k in FEATURES}])
        demand = int(round(float(self.model.predict(row)[0]) * row.registered[0]))
        recommended = int(np.ceil(demand * 1.05))
        surplus = max(planned_meals - demand, 0)
        return {"demand": demand, "recommended": recommended, "planned": planned_meals,
                "surplus": surplus, "saving": max(planned_meals - recommended, 0)}
