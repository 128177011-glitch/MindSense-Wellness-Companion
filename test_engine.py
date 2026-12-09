
import pandas as pd
from pathlib import Path
from mindsense_engine import predict_recording

# Load dataset
data_path = Path("data/eda.csv")
df = pd.read_csv(data_path)

# Select one participant with both recording conditions
phase_counts = df.groupby("username")["phase"].nunique()
paired_users = phase_counts[phase_counts == 2].index

if len(paired_users) == 0:
    raise ValueError("No participant with both phases found.")

sample_user = paired_users[0]

print("\nMINDSENSE ENGINE TEST")
print("=" * 45)

# Test relaxation and stress-induction recordings
for phase in ["relax", "stress"]:

    recording = df[
        (df["username"] == sample_user) &
        (df["phase"].str.lower() == phase)
    ].copy()

    result = predict_recording(recording)

    print("\nOriginal condition:", phase.upper())
    print("Model estimate:", result["prediction"])
    print("Relaxation likelihood score:", result["relax_score"])
    print("Stress likelihood score:", result["stress_score"])
    print("Observations:", result["observations"])

print("\nMINDSENSE ENGINE TEST COMPLETED!")
