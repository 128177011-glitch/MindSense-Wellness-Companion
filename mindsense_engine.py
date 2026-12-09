
import joblib
import pandas as pd
from pathlib import Path


# ==========================================
# LOAD TRAINED HMM BUNDLE
# ==========================================

BASE_DIR = Path(__file__).parent

MODEL_PATH = BASE_DIR / "models" / "mindsense_hmm_bundle.pkl"


def load_models():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "MindSense HMM model bundle not found."
        )

    bundle = joblib.load(MODEL_PATH)

    return {
        "relax_hmm": bundle["relax_hmm"],
        "stress_hmm": bundle["stress_hmm"],
        "scaler": bundle["scaler"],
        "features": bundle["features"]
    }


# ==========================================
# PREDICT EXPERIMENTAL RECORDING CONDITION
# ==========================================

def predict_recording(recording):

    models = load_models()

    relax_model = models["relax_hmm"]
    stress_model = models["stress_hmm"]
    scaler = models["scaler"]
    features = models["features"]

    required_columns = ["time_sec"] + features

    missing = [
        column for column in required_columns
        if column not in recording.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    data = recording.copy()

    for column in required_columns:
        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        )

    data = data.dropna(
        subset=required_columns
    )

    data = data.sort_values(
        "time_sec",
        kind="stable"
    )

    if len(data) == 0:
        raise ValueError(
            "No valid observations available."
        )

    # Preserve original training feature order
    X = data[features]

    # Use original fitted scaler
    X_scaled = scaler.transform(X)

    # Calculate normalized log-likelihood
    relax_score = (
        relax_model.score(X_scaled) / len(X_scaled)
    )

    stress_score = (
        stress_model.score(X_scaled) / len(X_scaled)
    )

    # Compare experimental condition likelihoods
    prediction = (
        "Relaxation"
        if relax_score > stress_score
        else "Stress-Induction"
    )

    return {
        "prediction": prediction,
        "relax_score": float(relax_score),
        "stress_score": float(stress_score),
        "observations": len(data),
        "features": features
    }
