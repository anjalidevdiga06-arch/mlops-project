from modules.ml_model import (
    MODEL_VERSION,
    get_training_data_sha256,
    predict_suitability,
    train_model,
)


def test_model_prediction_contains_version_and_valid_probability():
    train_model.cache_clear()

    result = predict_suitability(
        skill_match=85,
        domain_match=1,
        degree_match=1,
        year_match=1,
        experience_match=1,
    )

    assert result["prediction"] in (0, 1)
    assert 0 <= result["probability"] <= 100
    assert 0 <= result["accuracy"] <= 100
    assert result["model_version"] == MODEL_VERSION
    assert result["training_data_sha256"] == get_training_data_sha256()
    assert result["report"]


def test_domain_match_percentage_matches_normalized_input():
    as_percentage = predict_suitability(85, 100, 1, 1, 1)
    as_fraction = predict_suitability(85, 1, 1, 1, 1)

    assert as_percentage["prediction"] == as_fraction["prediction"]
    assert as_percentage["probability"] == as_fraction["probability"]
