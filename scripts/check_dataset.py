
import csv

# Read the processed dataset
with open("data/processed/shots.csv", newline="") as f:
    shots = list(csv.DictReader(f))

# Check the number of observations
print("Total shots:", len(shots))

# Check unique shot and match IDs
shot_ids = {shot["shot_id"] for shot in shots}
match_ids = {shot["match_id"] for shot in shots}

print("Unique shot IDs:", len(shot_ids))
print("Unique matches:", len(match_ids))

# Check missing values in important columns
fields = [
    "distance",
    "angle",
    "body_part",
    "shot_type",
    "technique",
    "play_pattern",
    "statsbomb_xg"
]

print("\nMissing values:")

for field in fields:
    missing = sum(shot[field] == "" for shot in shots)
    print(f"{field}: {missing}")

# Check freeze-frame and pass information
freeze_frames = sum(
    shot["freeze_frame_available"] == "1"
    for shot in shots
)

key_passes = sum(
    shot["key_pass_id"] != ""
    for shot in shots
)

print("\nFreeze-frame available:", freeze_frames)
print("Key pass ID available:", key_passes)
