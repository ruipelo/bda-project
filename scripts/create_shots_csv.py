
import json
import csv
import math
from pathlib import Path
from collections import Counter

input_dir = Path("data/processed/shot_matches")
output_file = Path("data/processed/shots.csv")

rows = []
# Loop through all matches
for file in sorted(input_dir.glob("*.json")):

    with open(file, "r") as f:
        match_shots = json.load(f)

    # loop for going through all shots.
    for item in match_shots:

        event = item["shot_event"]
        shot = event["shot"]

        # going through every pass that led to goal
        # every goal has not pass item
        key_pass = item["key_pass_event"]

        if key_pass is not None:
            pass_data = key_pass.get("pass", {})
        else:
            pass_data = None

        # Shot coordinates 
        # x = depth , x = {0,120} 120 means closer to opponents side 0 own side
        # y = width between {0,80} 
        x, y = event["location"][:2]

        # Distance to goal center
        dx = 120 - x
        dy = 40 - y

        distance = math.sqrt(dx**2 + dy**2)
        # Goalposts are at cordinates 
        # Angle between the goalposts
        a = (dx, 36 - y)
        b = (dx, 44 - y)

        cross = abs(a[0] * b[1] - a[1] * b[0])
        dot = a[0] * b[0] + a[1] * b[1]

        angle = math.degrees(math.atan2(cross, dot))

        # Freeze-frame information -> this tells where opponent players are
        freeze_frame = shot.get("freeze_frame", [])

        if freeze_frame is None:
            freeze_frame = []

        # Pass information
        if pass_data is not None:
            pass_cross = int(pass_data.get("cross", False))
            pass_through_ball = int(
                pass_data.get("through_ball", False)
            )
            pass_height = pass_data.get(
                "height", {}
            ).get("name", "")
        else:
            pass_cross = ""
            pass_through_ball = ""
            pass_height = ""

        # one row for each shot
        row = {
            "league": item["league"],
            "season": item["season"],
            "match_id": item["match_id"],
            "shot_id": event["id"],

            "team": event["team"]["name"],
            "team_id": event["team"]["id"],
            "player": event["player"]["name"],

            "goal": int(shot["outcome"]["name"] == "Goal"),
            "shot_outcome": shot["outcome"]["name"],

            "shot_x": x,
            "shot_y": y,
            "distance": round(distance, 4),
            "angle": round(angle, 4),

            "body_part": shot["body_part"]["name"],
            "shot_type": shot["type"]["name"],
            "technique": shot["technique"]["name"],

            "first_time": int(shot.get("first_time", False)),
            "one_on_one": int(shot.get("one_on_one", False)),
            "under_pressure": int(
                event.get("under_pressure", False)
            ),

            "play_pattern": event["play_pattern"]["name"],

            "statsbomb_xg": shot["statsbomb_xg"],

            "freeze_frame_available": int(
                "freeze_frame" in shot
            ),
            "freeze_frame_count": len(freeze_frame),

            "key_pass_id": shot.get("key_pass_id", ""),
            "pass_cross": pass_cross,
            "pass_through_ball": pass_through_ball,
            "pass_height": pass_height
        }

        rows.append(row)

# Save the CSV
if not rows:
    raise ValueError("No shots found!")

output_file.parent.mkdir(parents=True, exist_ok=True)

with open(output_file, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

# Print summary
league_counts = Counter(row["league"] for row in rows)

print("Matches processed:", len(list(input_dir.glob("*.json"))))
print("Total shots:", len(rows))
print("Total goals:", sum(row["goal"] for row in rows))

for league, count in league_counts.items():
    print(f"{league}: {count} shots")

print("CSV saved to:", output_file)
