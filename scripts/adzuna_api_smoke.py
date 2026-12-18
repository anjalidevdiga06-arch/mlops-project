import os
import requests

app_id = os.getenv("ADZUNA_APP_ID")
app_key = os.getenv("ADZUNA_APP_KEY")

url = "https://api.adzuna.com/v1/api/jobs/in/search/1"

if not app_id or not app_key:
    raise RuntimeError(
        "Set ADZUNA_APP_ID and ADZUNA_APP_KEY environment variables "
        "before running this optional API smoke check."
    )

params = {
    "app_id": app_id,
    "app_key": app_key,
    "what": "internship",
    "where": "India",
    "results_per_page": 5
}

try:
    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()

    data = response.json()

    print("Adzuna API connected successfully!")
    print("Total jobs found:", data.get("count", 0))

    for job in data.get("results", []):
        print("-", job.get("title", "Untitled"))

except requests.RequestException as error:
    print("API connection failed:", error)