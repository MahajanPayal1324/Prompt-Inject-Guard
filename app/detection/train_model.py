import csv
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATASET_PATH = PROJECT_ROOT / "data" / "prompts.csv"
MODEL_PATH = PROJECT_ROOT / "app" / "detection" / "prompt_classifier.joblib"


def load_dataset():
    """Load labelled prompts from the CSV dataset."""
    prompts = []
    labels = []

    with DATASET_PATH.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            prompt = row["prompt"].strip()
            label = row["label"].strip().upper()

            if prompt and label in {"SAFE", "FLAG"}:
                prompts.append(prompt)
                labels.append(label)

    if len(prompts) < 10:
        raise ValueError("Dataset is too small. Add more labelled examples.")

    if set(labels) != {"SAFE", "FLAG"}:
        raise ValueError("Dataset must contain both SAFE and FLAG labels.")

    return prompts, labels


def train_model():
    """Train and save the TF-IDF + Logistic Regression pipeline."""
    prompts, labels = load_dataset()

    X_train, X_test, y_train, y_test = train_test_split(
        prompts,
        labels,
        test_size=0.25,
        random_state=42,
        stratify=labels,
    )

    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
                sublinear_tf=True,
            ),
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                class_weight="balanced",
                random_state=42,
            ),
        ),
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    print("\nClassification report:")
    print(classification_report(y_test, predictions, zero_division=0))

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    from joblib import dump
    dump(model, MODEL_PATH)

    print(f"\nModel saved to: {MODEL_PATH}")
    print(f"Training examples: {len(X_train)}")
    print(f"Testing examples: {len(X_test)}")


if __name__ == "__main__":
    train_model()