from modules.recommendation_engine import (
    calculate_match,
    check_eligibility,
    rank_internships,
)


def test_calculate_match_normalizes_skill_aliases():
    result = calculate_match(
        ["Python", "ML", " NLP "],
        ["python", "Machine Learning", "Natural Language Processing"],
    )

    assert result == {
        "match_percentage": 100.0,
        "matched_skills": [
            "machine learning",
            "natural language processing",
            "python",
        ],
        "missing_skills": [],
    }


def test_empty_required_skills_have_zero_match():
    result = calculate_match(["Python"], [])

    assert result["match_percentage"] == 0
    assert result["matched_skills"] == []
    assert result["missing_skills"] == []


def test_rank_internships_prioritizes_eligible_matches():
    internships = [
        {
            "title": "Ineligible exact match",
            "skills": ["Python"],
            "domain": "AI/ML",
            "work_mode": "Remote",
            "eligible_degree": "BE/BTech",
            "eligible_year": "4th Year",
        },
        {
            "title": "Eligible exact match",
            "skills": ["Python"],
            "domain": "AI/ML",
            "work_mode": "Remote",
            "eligible_degree": "Any",
            "eligible_year": "Any",
        },
    ]

    results = rank_internships(
        student_skills=["Python"],
        internships=internships,
        preferred_domain="AI/ML",
        preferred_work_mode="Remote",
        student_degree="BSc",
        student_year="2nd Year",
        experience_level="Beginner",
    )

    assert [item["title"] for item in results] == [
        "Eligible exact match",
        "Ineligible exact match",
    ]
    assert results[0]["match_percentage"] == 100
    assert results[0]["eligible"] is True
    assert results[1]["eligible"] is False


def test_unspecified_source_eligibility_fields_do_not_disqualify_listing():
    result = check_eligibility(
        "B.Tech",
        "2027",
        "Beginner",
        {
            "eligible_degree": "Not provided by source",
            "eligible_year": "Not provided by source",
        },
    )

    assert result["eligible"] is True
    assert result["degree_match"] is True
    assert result["year_match"] is True
