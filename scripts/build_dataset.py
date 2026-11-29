
import json
from pathlib import Path
from urllib.request import urlopen

# StatsBomb Open Data
base_url = "https://raw.githubusercontent.com/statsbomb/open-data/master/data"

# Data from Premier League, La liga and seria A from season 2015/16
leagues = [
    ("Premier League", 2, 27),
    ("La Liga", 11, 27),
    ("Serie A", 12, 27)
]

MAX_MATCHES = None

# downloaded shots to this folder
output_dir = Path("data/processed/shot_matches")
output_dir.mkdir(parents=True, exist_ok=True)

for league, competition_id, season_id in leagues:
    url = f"{base_url}/matches/{competition_id}/{season_id}.json"
    with urlopen(url, timeout=60) as response:
        matches = json.load(response)

    print(f"\n{league}: {len(matches)} matches available")

    # Select matches for downloading
    selected_matches = (
        matches if MAX_MATCHES is None
        else matches[:MAX_MATCHES]
    )

    for match in selected_matches:

        match_id = match["match_id"]
        output_file = output_dir / f"{match_id}.json"

        # Skip matches that have already been downloaded
        if output_file.exists():
            print(f"Match {match_id}: already saved")
            continue

        # Download all events from the match
        url = f"{base_url}/events/{match_id}.json"

        with urlopen(url, timeout=60) as response:
            events = json.load(response)

        # Create a dictionary of events by ID
        events_by_id = {
            event["id"]: event for event in events
        }

        shot_data = []

        for event in events:

            # Only keep shots
            if event["type"]["name"] != "Shot":
                continue

            # Find the pass leading to the shot
            key_pass_id = event["shot"].get("key_pass_id")
            key_pass = events_by_id.get(key_pass_id)

            # Save the shot and its associated pass
            shot_data.append({
                "league": league,
                "season": "2015/16",
                "match_id": match_id,
                "shot_event": event,
                "key_pass_event": key_pass
            })

        # Save one file per match
        temporary_file = output_file.with_suffix(".tmp")

        with open(temporary_file, "w") as f:
            json.dump(shot_data, f)

        temporary_file.replace(output_file)

        print(f"Match {match_id}: saved {len(shot_data)} shots")

print("\nFinished!")
