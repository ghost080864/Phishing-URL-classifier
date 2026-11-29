"""
Train and compare two models on a labelled URL dataset.

Usage:
    python train.py                    # uses data/urls.csv (synthetic)
    python train.py --data my.csv      # CSV with columns: url,label (1 = phishing)
"""
import argparse

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from features import FEATURE_NAMES, extract_features


def evaluate(name, model, X_test, y_test):
    pred = model.predict(X_test)
    print(f"{name:<20} accuracy={accuracy_score(y_test, pred):.3f}  precision={precision_score(y_test, pred):.3f}  "
          f"recall={recall_score(y_test, pred):.3f}  f1={f1_score(y_test, pred):.3f}")
    return pred


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/urls.csv")
    ap.add_argument("--out", default="model.joblib")
    args = ap.parse_args()

    df = pd.read_csv(args.data).dropna()
    X = np.array([extract_features(u) for u in df["url"]], dtype=float)
    y = df["label"].astype(int).to_numpy()
    print(f"Loaded {len(df)} URLs ({y.sum()} phishing, {len(y) - y.sum()} legitimate), {X.shape[1]} features\n")

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

    logreg = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X_train, y_train)
    forest = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1).fit(X_train, y_train)

    print("Results on the held-out test set (20% of the data):")
    evaluate("Logistic Regression", logreg, X_test, y_test)
    pred = evaluate("Random Forest", forest, X_test, y_test)

    tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
    print(f"\nConfusion matrix (Random Forest): TN={tn} FP={fp} FN={fn} TP={tp}")
    print("FP = safe URLs wrongly flagged, FN = phishing URLs missed\n")

    order = np.argsort(forest.feature_importances_)[::-1][:8]
    print("Most important features:")
    for i in order:
        print(f"  {FEATURE_NAMES[i]:<20} {forest.feature_importances_[i]:.3f}")

    joblib.dump(forest, args.out)
    print(f"\nSaved model to {args.out}")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        idx = np.argsort(forest.feature_importances_)
        plt.figure(figsize=(7, 6))
        plt.barh([FEATURE_NAMES[i] for i in idx], forest.feature_importances_[idx], color="#3b82f6")
        plt.xlabel("Importance")
        plt.title("What the model looks at")
        plt.tight_layout()
        plt.savefig("feature_importance.png", dpi=120)
        print("Saved feature_importance.png")
    except ImportError:
        pass


if __name__ == "__main__":
    main()
