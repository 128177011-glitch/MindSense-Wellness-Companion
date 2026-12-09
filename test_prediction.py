
import joblib
import pandas as pd

# ---------------------------------------
# LOAD MODEL AND DATASET
# ---------------------------------------

bundle = joblib.load("models/mindsense_hmm_bundle.pkl")

df = pd.read_csv("data/eda.csv")

features = bundle["features"]
scaler = bundle["scaler"]

relax_model = bundle["relax_hmm"]
stress_model = bundle["stress_hmm"]

print("\nMINDSENSE HMM PREDICTION TEST")
print("=" * 50)

# ---------------------------------------
# CLEAN DATA
# ---------------------------------------

for col in ["time_sec"] + features:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df["phase"] = df["phase"].astype(str).str.lower().str.strip()

df = df.dropna(
    subset=["username", "phase", "time_sec"] + features
)

df = df[df["phase"].isin(["relax", "stress"])]

# ---------------------------------------
# SELECT SAMPLE PARTICIPANT
# ---------------------------------------

phase_counts = df.groupby("username")["phase"].nunique()

paired_users = phase_counts[phase_counts == 2].index

if len(paired_users) == 0:
    raise ValueError("No participant with both phases found.")

sample_user = paired_users[0]

print("\nSample recording selected.")

# ---------------------------------------
# PREDICTION
# ---------------------------------------

for phase in ["relax", "stress"]:

    recording = df[
        (df["username"] == sample_user) &
        (df["phase"] == phase)
    ].sort_values("time_sec", kind="stable")

    X = recording[features]

    # Preserve feature names during scaling
    X_scaled = scaler.transform(X)

    relax_score = relax_model.score(X_scaled) / len(X_scaled)
    stress_score = stress_model.score(X_scaled) / len(X_scaled)

    prediction = (
        "relax"
        if relax_score > stress_score
        else "stress"
    )

    expected = phase

    print("\n" + "-" * 40)
    print("Original condition:", phase.upper())
    print("Observations:", len(X))

    print("Relaxation score:", relax_score)
    print("Stress score:", stress_score)

    print("Model estimate:", prediction.upper())

    print(
        "Correct:",
        prediction == expected
    )

print("\nPREDICTION TEST COMPLETED!")
