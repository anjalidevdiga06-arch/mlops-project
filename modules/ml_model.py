
import hashlib
import json
import os
from pathlib import Path
import pandas as pd
from functools import lru_cache

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report


# -----------------------------------------
# FILE PATHS
# -----------------------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(
    BASE_DIR,
    "data",
    "ml_training_data.csv"
)
MODEL_METADATA_PATH = Path(__file__).with_name("model_metadata.json")

with MODEL_METADATA_PATH.open(encoding="utf-8") as metadata_file:
    MODEL_METADATA = json.load(metadata_file)

MODEL_VERSION = MODEL_METADATA["model_version"]
FEATURE_COLUMNS = MODEL_METADATA["feature_columns"]
TARGET_COLUMN = MODEL_METADATA["target_column"]


# -----------------------------------------
# LOAD TRAINING DATA
# -----------------------------------------

def load_training_data():

    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            "ml_training_data.csv not found inside the data folder."
        )

    data = pd.read_csv(DATA_PATH)

    required_columns = FEATURE_COLUMNS + [TARGET_COLUMN]

    missing_columns = [
        column for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns in training dataset: {missing_columns}"
        )

    try:
        data[required_columns] = data[required_columns].apply(
            pd.to_numeric,
            errors="raise",
        )
    except (TypeError, ValueError) as error:
        raise ValueError(
            "Training data feature and target columns must be numeric."
        ) from error

    if data[required_columns].isna().any().any():
        raise ValueError("Training data cannot contain missing values.")

    if not set(data[TARGET_COLUMN].unique()).issubset({0, 1}):
        raise ValueError("Training target values must be 0 or 1.")

    if data[TARGET_COLUMN].nunique() < 2:
        raise ValueError(
            "Training data must contain both suitable (1) "
            "and not suitable (0) examples."
        )

    return data


# -----------------------------------------
# TRAIN MACHINE LEARNING MODEL
# -----------------------------------------

@lru_cache(maxsize=1)
def train_model():

    data = load_training_data()

    X = data[FEATURE_COLUMNS]
    y = data[TARGET_COLUMN]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=MODEL_METADATA["test_size"],
        random_state=MODEL_METADATA["random_state"],
        stratify=y
    )

    model = LogisticRegression(
        max_iter=MODEL_METADATA["max_iter"],
        random_state=MODEL_METADATA["random_state"]
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    report = classification_report(
        y_test,
        predictions,
        zero_division=0
    )

    return model, accuracy, report


def get_training_data_sha256():
    return hashlib.sha256(Path(DATA_PATH).read_bytes()).hexdigest()


# -----------------------------------------
# PREDICT INTERNSHIP SUITABILITY
# -----------------------------------------

def predict_suitability(
    skill_match,
    domain_match,
    degree_match,
    year_match,
    experience_match
):

    model, accuracy, report = train_model()
    input_data = preprocess_prediction_features(
        skill_match,
        domain_match,
        degree_match,
        year_match,
        experience_match,
    )

    prediction = model.predict(input_data)[0]

    probability = model.predict_proba(input_data)[0][1]

    return {
        "prediction": int(prediction),
        "probability": round(float(probability) * 100, 2),
        "accuracy": round(float(accuracy) * 100, 2),
        "report": report,
        "model_version": MODEL_VERSION,
        "training_data_sha256": get_training_data_sha256(),
    }


def preprocess_prediction_features(
    skill_match,
    domain_match,
    degree_match,
    year_match,
    experience_match,
):
    normalized_domain_match = float(domain_match)
    if normalized_domain_match > 1:
        normalized_domain_match /= 100

    return pd.DataFrame([{
        "skill_match": float(skill_match),
        "domain_match": normalized_domain_match,
        "degree_match": int(bool(degree_match)),
        "year_match": int(bool(year_match)),
        "experience_match": int(bool(experience_match)),
    }], columns=FEATURE_COLUMNS)


# -----------------------------------------
# TEST MODEL
# -----------------------------------------

if __name__ == "__main__":

    model, accuracy, report = train_model()

    print("\n================================")
    print("       INTERNALIGN AI MODEL")
    print("================================")

    print("\nModel: Logistic Regression")

    print("\nModel Accuracy:")
    print(f"{accuracy * 100:.2f}%")

    print("\nClassification Report:")
    print(report)

    result = predict_suitability(
        skill_match=85,
        domain_match=1,
        degree_match=1,
        year_match=1,
        experience_match=1
    )

    print("\nSample Internship Prediction:")

    print("Prediction:", result["prediction"])
    print("Suitability Probability:", result["probability"], "%")

    if result["prediction"] == 1:
        print("Result: Suitable Internship")
    else:
        print("Result: Not Suitable Internship")
