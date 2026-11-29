
import json
from collections import Counter
from urllib.request import urlopen

# StatsBomb data
base_url = "https://raw.githubusercontent.com/statsbomb/open-data/master/data"

# Selected leagues (2015/16)
leagues = [
    ("Premier League", 2, 27),
    ("La Liga", 11, 27),
    ("Serie A", 12, 27)
]

# Variables inside the shot dictionary
shot_fields = [
    "body_part",
    "type",
    "technique",
    "first_time",
    "one_on_one",
    "freeze_frame",
    "statsbomb_xg",
    "key_pass_id"
]

# Variables at the event level
event_fields = [
    "location",
    "under_pressure",
    "play_pattern"
]

for name, competition_id, season_id in leagues:

    # Get match list
    url = f"{base_url}/matches/{competition_id}/{season_id}.json"

    with urlopen(url) as response:
        matches = json.load(response)

    counts = Counter()
    total_shots = 0
    total_goals = 0

    # Check the first 10 matches
    for match in matches[:10]:

        match_id = match["match_id"]
        url = f"{base_url}/events/{match_id}.json"

        with urlopen(url) as response:
            events = json.load(response)

        # Select shots
        shots = [
            event for event in events
            if event["type"]["name"] == "Shot"
        ]

        total_shots += len(shots)

        for shot in shots:

            if shot["shot"]["outcome"]["name"] == "Goal":
                total_goals += 1

            # Count shot variables
            for field in shot_fields:
                if field in shot["shot"]:
                    counts[field] += 1

            # Count event variables
            for field in event_fields:
                if field in shot:
                    counts[field] += 1

    # Print summary
    print(f"\n{name}")
    print(f"Matches checked: 10")
    print(f"Total shots: {total_shots}")
    print(f"Total goals: {total_goals}")

    print("\nVariable counts:")
    for field in shot_fields + event_fields:
        print(f"{field}: {counts[field]}/{total_shots}")

    print("-" * 40)
