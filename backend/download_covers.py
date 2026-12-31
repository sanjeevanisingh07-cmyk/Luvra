import json
import re
import time
from pathlib import Path
from urllib.parse import quote
from difflib import SequenceMatcher

import requests

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "games.json"
IMAGE_DIR = ROOT / "frontend" / "public" / "game-covers"

IMAGE_DIR.mkdir(parents=True, exist_ok=True)

with open(DATA_FILE, "r", encoding="utf-8-sig") as f:
    games = json.load(f)

session = requests.Session()
session.headers.update({"User-Agent": "LuvraGameCoverDownloader/1.0"})

def clean_name(name):
    return re.sub(r"[^a-z0-9 ]", "", name.lower()).strip()

downloaded = []
missing = []

for index, game in enumerate(games, start=1):
    title = game["title"]
    filename = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    image_path = IMAGE_DIR / f"{filename}.jpg"

    if image_path.exists():
        downloaded.append(title)
        print(f"[{index}/{len(games)}] Already exists: {title}")
        continue

    try:
        url = (
            "https://store.steampowered.com/api/storesearch/"
            f"?term={quote(title)}&l=english&cc=US"
        )

        response = session.get(url, timeout=15)
        response.raise_for_status()
        items = response.json().get("items", [])

        if not items:
            missing.append(title)
            print(f"[{index}/{len(games)}] Not found: {title}")
            continue

        target = clean_name(title)

        best = max(
            items,
            key=lambda item: SequenceMatcher(
                None, target, clean_name(item["name"])
            ).ratio()
        )

        similarity = SequenceMatcher(
            None, target, clean_name(best["name"])
        ).ratio()

        if similarity < 0.65:
            missing.append(title)
            print(f"[{index}/{len(games)}] Uncertain match: {title} -> {best['name']}")
            continue

        image_url = (
            f"https://cdn.cloudflare.steamstatic.com/"
            f"steam/apps/{best['id']}/library_600x900.jpg"
        )

        image_response = session.get(image_url, timeout=20)
        image_response.raise_for_status()

        if len(image_response.content) < 1000:
            missing.append(title)
            print(f"[{index}/{len(games)}] Invalid image: {title}")
            continue

        image_path.write_bytes(image_response.content)
        downloaded.append(title)

        print(f"[{index}/{len(games)}] Downloaded: {title}")

    except Exception as error:
        missing.append(title)
        print(f"[{index}/{len(games)}] Failed: {title} ({error})")

    time.sleep(0.3)

report = {
    "downloaded": downloaded,
    "missing": missing,
    "total_downloaded": len(downloaded),
    "total_missing": len(missing)
}

with open(IMAGE_DIR / "download_report.json", "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2, ensure_ascii=False)

print("\nDownload complete!")
print(f"Downloaded: {len(downloaded)}")
print(f"Missing: {len(missing)}")
print(f"Total games: {len(games)}")
