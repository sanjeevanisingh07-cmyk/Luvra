import json
import re
import time
from pathlib import Path
from difflib import SequenceMatcher
from urllib.parse import quote

import requests

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "games.json"
REPORT_FILE = ROOT / "data" / "metadata_report.json"

session = requests.Session()
session.headers.update({"User-Agent": "LuvraGameMetadata/1.0"})

def normalize(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())

def similarity(a, b):
    return SequenceMatcher(None, normalize(a), normalize(b)).ratio()

def get_release_year(date_text):
    match = re.search(r"\b(19|20)\d{2}\b", date_text or "")
    return int(match.group()) if match else None

with open(DATA_FILE, "r", encoding="utf-8-sig") as file:
    games = json.load(file)

report = {
    "matched": [],
    "skipped": [],
    "failed": []
}

for index, game in enumerate(games, start=1):
    title = game["title"]
    print(f"[{index}/{len(games)}] Checking: {title}")

    try:
        search_url = (
            "https://store.steampowered.com/api/storesearch/"
            f"?term={quote(title)}&l=english&cc=us"
        )

        response = session.get(search_url, timeout=20)
        response.raise_for_status()
        results = response.json().get("items", [])

        if not results:
            report["skipped"].append({
                "title": title,
                "reason": "No Steam search results"
            })
            print("  Skipped: no results")
            time.sleep(0.4)
            continue

        best = max(
            results,
            key=lambda item: similarity(title, item.get("name", ""))
        )

        candidate_name = best.get("name", "")
        score = similarity(title, candidate_name)

        if score < 0.82:
            report["skipped"].append({
                "title": title,
                "candidate": candidate_name,
                "similarity": round(score, 3),
                "reason": "Uncertain title match"
            })
            print(f"  Skipped: uncertain match ({candidate_name}, {score:.2f})")
            time.sleep(0.4)
            continue

        app_id = best["id"]
        details_url = (
            "https://store.steampowered.com/api/appdetails/"
            f"?appids={app_id}&l=english&cc=us"
        )

        details_response = session.get(details_url, timeout=20)
        details_response.raise_for_status()
        details_data = details_response.json().get(str(app_id), {})

        if not details_data.get("success"):
            report["skipped"].append({
                "title": title,
                "candidate": candidate_name,
                "reason": "Steam details unavailable"
            })
            print("  Skipped: details unavailable")
            time.sleep(0.4)
            continue

        details = details_data["data"]
        official_name = details.get("name", "")
        verification_score = similarity(title, official_name)

        if verification_score < 0.82:
            report["skipped"].append({
                "title": title,
                "candidate": official_name,
                "similarity": round(verification_score, 3),
                "reason": "Details title verification failed"
            })
            print(f"  Skipped: verification failed ({official_name})")
            time.sleep(0.4)
            continue

        release_date = details.get("release_date", {}).get("date", "")
        release_year = get_release_year(release_date)

        game["store_url"] = f"https://store.steampowered.com/app/{app_id}/"
        game["steam_app_id"] = app_id

        if release_year:
            game["release_year"] = release_year

        report["matched"].append({
            "title": title,
            "steam_name": official_name,
            "steam_app_id": app_id,
            "release_date": release_date,
            "release_year": release_year,
            "similarity": round(verification_score, 3)
        })

        print(f"  Matched: {official_name} ({release_year or 'year unavailable'})")

    except Exception as error:
        report["failed"].append({
            "title": title,
            "reason": str(error)
        })
        print(f"  Failed: {error}")

    time.sleep(0.4)

with open(DATA_FILE, "w", encoding="utf-8") as file:
    json.dump(games, file, indent=2, ensure_ascii=False)

with open(REPORT_FILE, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=2, ensure_ascii=False)

print("\nMetadata enrichment complete!")
print("Matched:", len(report["matched"]))
print("Skipped:", len(report["skipped"]))
print("Failed:", len(report["failed"]))
print("Report saved to:", REPORT_FILE)
