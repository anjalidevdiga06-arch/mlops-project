from datetime import datetime, timezone
from pathlib import Path

import streamlit as st
from streamlit.testing.v1 import AppTest

import modules.internship_sources as internship_sources


APP_PATH = Path(__file__).resolve().parents[1] / "app" / "main.py"


def test_find_internships_renders_live_record_without_stipend(monkeypatch):
    listing = internship_sources.jobicy_job_to_record(
        {
            "jobTitle": "Data Analyst Intern",
            "jobDescription": "Support analytics projects.",
            "companyName": "Example Co",
            "jobType": "Internship",
            "url": "https://example.com/careers/intern",
            "pubDate": datetime.now(timezone.utc).isoformat(),
        }
    )
    monkeypatch.setattr(
        internship_sources,
        "fetch_adzuna_internships",
        lambda *args, **kwargs: ([], []),
    )
    monkeypatch.setattr(
        internship_sources,
        "fetch_jobicy_internships",
        lambda: ([listing], []),
    )
    monkeypatch.setattr(
        internship_sources,
        "fetch_greenhouse_internships",
        lambda: ([], []),
    )
    monkeypatch.setattr(
        internship_sources,
        "fetch_lever_internships",
        lambda: ([], []),
    )
    monkeypatch.setenv("SUPABASE_URL", "")
    monkeypatch.setenv("SUPABASE_KEY", "")
    st.cache_data.clear()

    app = AppTest.from_file(str(APP_PATH)).run(timeout=30)
    assert not app.exception

    next(
        button for button in app.button if button.label == "Continue as Guest"
    ).click().run(timeout=30)
    next(
        button for button in app.button if button.label == "Get Started 🚀"
    ).click().run(timeout=30)
    next(
        radio for radio in app.radio if radio.label == "Navigation"
    ).set_value("Find Internships").run(timeout=30)

    assert not app.exception
    assert any(
        link.label == "Apply Now"
        and link.url == "https://example.com/careers/intern"
        for link in app.get("link_button")
    )
    assert any(
        "Not disclosed" in markdown.value for markdown in app.markdown
    )
    assert {
        metric.label: metric.value for metric in app.metric
    }["Fetched listings"] == "1"
    assert any(
        button.label == "Refresh listings" for button in app.button
    )

    next(
        field for field in app.text_input if field.label == "Search internships"
    ).set_value("(").run(timeout=30)

    assert not app.exception
