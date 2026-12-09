
import joblib
from pathlib import Path

MODEL_PATH = Path("models/mindsense_hmm_bundle.pkl")

print("\nMINDSENSE HMM MODEL INSPECTION")
print("=" * 45)

if not MODEL_PATH.exists():
    print("ERROR: Model file not found!")
else:
    try:
        bundle = joblib.load(MODEL_PATH)

        print("Model bundle loaded successfully!")
        print("\nBundle type:", type(bundle))

        if isinstance(bundle, dict):
            print("\nBUNDLE CONTENTS:")

            for key, value in bundle.items():
                print(f"\nName: {key}")
                print("Type:", type(value))

                if hasattr(value, "n_components"):
                    print("HMM states:", value.n_components)

                if hasattr(value, "means_"):
                    print("HMM means shape:", value.means_.shape)

                if hasattr(value, "transmat_"):
                    print("Transition matrix shape:", value.transmat_.shape)

        else:
            print("\nBundle contents:")
            print(vars(bundle))

    except Exception as error:
        print("\nERROR:", repr(error))

import joblib
from pathlib import Path
import sklearn

MODEL_PATH = Path("models/mindsense_hmm_bundle.pkl")

bundle = joblib.load(MODEL_PATH)

print("\nMINDSENSE MODEL DETAILS")
print("=" * 45)

print("\nSCIKIT-LEARN VERSION:")
print(sklearn.__version__)

print("\nFEATURES USED DURING TRAINING:")
print(bundle["features"])

print("\nSCALER DETAILS:")
print("Mean:", bundle["scaler"].mean_)
print("Scale:", bundle["scaler"].scale_)
print("Number of features:", bundle["scaler"].n_features_in_)

for name in ["relax_hmm", "stress_hmm"]:

    model = bundle[name]

    print(f"\n{name.upper()}")
    print("-" * 35)

    print("Hidden states:", model.n_components)
    print("Covariance type:", model.covariance_type)
    print("Start probabilities:")
    print(model.startprob_)

    print("Transition matrix:")
    print(model.transmat_)

    print("State means:")
    print(model.means_)

print("\nMODEL INSPECTION COMPLETED!")
