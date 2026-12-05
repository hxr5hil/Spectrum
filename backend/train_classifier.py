"""Evaluate the sector classifier, optionally refitting and exporting a model."""

import argparse
import re
from pathlib import Path

import joblib
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline

DATASET = Path(__file__).resolve().parent.parent / "models/Datasets/labelled.csv"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Refit on all rows and save to this path")
    args = parser.parse_args()

    rows = pd.read_csv(DATASET).dropna(subset=["Heading", "Category"])
    groups = rows["Heading"].map(lambda title: re.sub(r"\W+", " ", title.casefold()).strip())
    rows = rows.loc[groups.ne("")].copy()
    groups = groups.loc[rows.index]
    text = rows["Heading"] + " " + rows["Body"].fillna("").str.slice(0, 1000)
    labels = rows["Category"].str.strip()

    splitter = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    train, test = next(splitter.split(text, labels, groups))
    if set(groups.iloc[train]) & set(groups.iloc[test]):
        raise RuntimeError("The training and test splits share headlines.")

    x_train, x_test = text.iloc[train], text.iloc[test]
    y_train, y_test = labels.iloc[train], labels.iloc[test]
    categories = sorted(labels.unique())
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(max_features=15000, stop_words="english", ngram_range=(1, 2))),
        ("clf", LogisticRegression(max_iter=1000, C=2.0)),
    ])

    baseline = DummyClassifier(strategy="most_frequent").fit(x_train, y_train)
    pipeline.fit(x_train, y_train)
    prediction = pipeline.predict(x_test)
    print(f"Dataset rows: {len(rows):,} | Train: {len(train):,} | Test: {len(test):,}")
    for name, predictions in [("Majority baseline", baseline.predict(x_test)), ("TF-IDF + logistic regression", prediction)]:
        macro_f1 = f1_score(y_test, predictions, labels=categories, average="macro", zero_division=0)
        print(f"{name}: accuracy={accuracy_score(y_test, predictions):.4f}, macro-F1={macro_f1:.4f}")
    print(classification_report(y_test, prediction, labels=categories, zero_division=0))

    if args.output:
        pipeline.fit(text, labels)
        joblib.dump(pipeline, args.output)
        print(f"Saved model trained on all {len(rows):,} rows to {args.output}")


if __name__ == "__main__":
    main()
