
from pathlib import Path
from joblib import load

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    PROJECT_ROOT
    / "app"
    / "detection"
    / "prompt_classifier.joblib"
)

_model = None


def get_model():
    """Load the trained model once and reuse it."""
    global _model

    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                "Trained model not found. "
                "Run: python -m app.detection.train_model"
            )

        _model = load(MODEL_PATH)

    return _model


def classify_prompt(prompt: str) -> dict:
    """Classify a prompt using the trained ML model."""

    try:
        model = get_model()

        prediction = model.predict([prompt])[0]
        probabilities = model.predict_proba([prompt])[0]

        confidence = float(max(probabilities))

        return {
            "verdict": str(prediction),
            "confidence": round(confidence, 4),
            "available": True,
            "error": None,
        }

    except Exception as exc:
        return {
            "verdict": "UNAVAILABLE",
            "confidence": 0.0,
            "available": False,
            "error": f"{type(exc).__name__}: {exc}",
        }
