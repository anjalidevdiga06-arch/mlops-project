import pandas as pd

from modules.ml_model import (
    FEATURE_COLUMNS,
    TARGET_COLUMN,
    load_training_data,
    preprocess_prediction_features,
)


def test_training_data_loads_with_expected_features_and_labels():
    data = load_training_data()

    assert list(data[FEATURE_COLUMNS + [TARGET_COLUMN]].columns) == (
        FEATURE_COLUMNS + [TARGET_COLUMN]
    )
    assert not data[FEATURE_COLUMNS + [TARGET_COLUMN]].isna().any().any()
    assert set(data[TARGET_COLUMN].unique()) == {0, 1}
    assert all(
        pd.api.types.is_numeric_dtype(data[column])
        for column in FEATURE_COLUMNS + [TARGET_COLUMN]
    )


def test_prediction_preprocessing_normalizes_domain_and_boolean_flags():
    features = preprocess_prediction_features(85, 100, True, False, 1)

    assert list(features.columns) == FEATURE_COLUMNS
    assert features.iloc[0].to_dict() == {
        "skill_match": 85.0,
        "domain_match": 1.0,
        "degree_match": 1,
        "year_match": 0,
        "experience_match": 1,
    }
