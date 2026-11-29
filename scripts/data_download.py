import json
from urllib.request import urlopen

# Football data from statsbomb
base_url = "https://raw.githubusercontent.com/statsbomb/open-data/master/data"
# Leagues and seasons we want to study
leagues = [
    ("Premier League", 2, 27),
    ("La Liga", 11, 27),
    ("Serie A", 12, 27)
]

# Variables we want to examine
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

event_fields = [
    "location",
    "under_pressure",
    "play_pattern"
]

# Go through each league
for name, competition_id, season_id in leagues:

    # Download the match list
    url = f"{base_url}/matches/{competition_id}/{season_id}.json"

    print("Downloading:", url)

    with urlopen(url) as response:
        matches = json.load(response)

    print(f"\n{name}: {len(matches)} matches")

    # Download events from the first match
    match_id = matches[0]["match_id"]
    url = f"{base_url}/events/{match_id}.json"

    with urlopen(url) as response:
        events = json.load(response)

    # Select only shots
    shots = [
        event for event in events
        if event["type"]["name"] == "Shot"
    ]

    print(f"Match ID: {match_id}")
    print(f"Shots in sample match: {len(shots)}")

    # Check fields inside the shot dictionary
    print("\nShot variables:")

    for field in shot_fields:
        count = sum(field in shot["shot"] for shot in shots)
        print(f"  {field}: {count}/{len(shots)}")

    # Check fields at the event level
    print("\nOther event variables:")

    for field in event_fields:
        count = sum(field in shot for shot in shots)
        print(f"  {field}: {count}/{len(shots)}")

    print("-" * 40)
    # Examine one example shot
example = shots[0]

print("\nEXAMPLE SHOT")
print("Player:", example["player"]["name"])
print("Team:", example["team"]["name"])
print("Location:", example["location"])
print("Outcome:", example["shot"]["outcome"]["name"])
print("Body part:", example["shot"]["body_part"]["name"])
print("Shot type:", example["shot"]["type"]["name"])
print("Technique:", example["shot"]["technique"]["name"])
print("Under pressure:", example.get("under_pressure", False))
print("First time:", example["shot"].get("first_time", False))
print("StatsBomb xG:", example["shot"]["statsbomb_xg"])
print("Freeze-frame players:", len(example["shot"]["freeze_frame"]))
# Examine freeze-frame data
print("\nFREEZE FRAME EXAMPLE")

for player in example["shot"]["freeze_frame"][:3]:
    print(player)

