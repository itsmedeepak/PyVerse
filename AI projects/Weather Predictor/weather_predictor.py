"""
Weather Predictor - simple regression example using scikit-learn.

This script demonstrates:
- loading CSV data (features and target)
- splitting train/test
- training a simple RandomForestRegressor (or LinearRegression)
- saving the model with joblib
- making predictions from a CSV of new inputs
"""

import os
import argparse
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
import joblib

DEFAULT_MODEL = "weather_model.joblib"

def load_data(csv_path):
    """
    Expected CSV columns example:
    temp_prev, humidity_prev, wind_speed_prev, day_of_year, target_temp
    """
    df = pd.read_csv(csv_path)
    # simple check
    if 'target_temp' not in df.columns:
        raise ValueError("CSV must contain a 'target_temp' column as target.")
    X = df.drop(columns=['target_temp'])
    y = df['target_temp']
    return X, y

def train(csv_path, out_model=DEFAULT_MODEL):
    X, y = load_data(csv_path)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    mse = mean_squared_error(y_test, preds)
    print(f"Trained model. Test MSE: {mse:.4f}")
    joblib.dump(model, out_model)
    print(f"Saved model to: {out_model}")

def predict(model_path, inputs_csv, out_csv=None):
    model = joblib.load(model_path)
    X_new = pd.read_csv(inputs_csv)
    preds = model.predict(X_new)
    X_new['predicted_temp'] = preds
    if out_csv:
        X_new.to_csv(out_csv, index=False)
        print(f"Saved predictions to: {out_csv}")
    else:
        print(X_new)

def main():
    parser = argparse.ArgumentParser(description="Weather Predictor (simple example)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    t = sub.add_parser("train", help="Train model from CSV")
    t.add_argument("--data", required=True, help="CSV file with training data")
    t.add_argument("--out", default=DEFAULT_MODEL, help="Output model path")

    p = sub.add_parser("predict", help="Predict using trained model")
    p.add_argument("--model", required=True, help="Path to trained model (.joblib)")
    p.add_argument("--input", required=True, help="CSV file with feature rows to predict")
    p.add_argument("--out", default=None, help="Optional output CSV for predictions")

    args = parser.parse_args()
    if args.cmd == "train":
        train(args.data, args.out)
    elif args.cmd == "predict":
        predict(args.model, args.input, args.out)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
