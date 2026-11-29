import pandas as pd
import bambi as bmb
import arviz as az

df = pd.read_csv('data/processed/shots.csv')
seed = 42

# Simple listing showing every feature in the dataset and which ones to keep
predictors = [
    # "league",        # part of intercept for initial model
    # "season",        # part of intercept for initial model
    # "match_id",      # likely too insignificant to give a feature
    # "shot_id",
    "team",            # CATEGORICAL
    # "team_id",
    "player",          # CATEGORICAL
    "goal",            # NUMERICAL
    # "shot_outcome",  # Always "GOAL" when goal is 1 = data leakage
    # "shot_x",        # redundant given distance, angle
    # "shot_y",        # redundant given distance, angle
    "distance",        # NUMERICAL
    "angle",           # NUMERICAL
    "body_part",       # CATEGORICAL
    "shot_type",       # CATEGORICAL
    "technique",       # CATEGORICAL
    "first_time",      # NUMERICAL
    "one_on_one",      # NUMERICAL
    "under_pressure",  # NUMERICAL
    "play_pattern",    # CATEGORICAL
    # "statsbomb_xg",  # for benchmarking
    # "freeze_frame_available",
    # "freeze_frame_count",
    # "key_pass_id",
    # "pass_cross",
    # "pass_through_ball",
    # "pass_height"
]

# Model A: hierarchical model
priors_A = {
    # Fixed linear terms
    "Intercept": bmb.Prior("Normal", mu=0, sigma=1.5),
    "C(body_part, Treatment(reference=\"Right Foot\"))": bmb.Prior("Normal", mu=0, sigma=1),       # CATEGORICAL
    "C(shot_type, Treatment(reference=\"Open Play\"))": bmb.Prior("Normal", mu=0, sigma=1),        # CATEGORICAL
    "C(technique, Treatment(reference=\"Normal\"))": bmb.Prior("Normal", mu=0, sigma=1),           # CATEGORICAL
    "C(play_pattern, Treatment(reference=\"Regular Play\"))": bmb.Prior("Normal", mu=0, sigma=1),  # CATEGORICAL
    "first_time": bmb.Prior("Normal", mu=0, sigma=1),      # NUMERICAL
    "one_on_one": bmb.Prior("Normal", mu=0, sigma=1),      # NUMERICAL
    "under_pressure": bmb.Prior("Normal", mu=0, sigma=1),  # NUMERICAL

    # fixed nonlinear (B-spline) terms
    "bs(distance, df=5)": bmb.Prior("Normal", mu=0, sigma=1.5),  # NUMERICAL
    "bs(angle, df=5)": bmb.Prior("Normal", mu=0, sigma=1.5),     # NUMERICAL

    # per-entry varying intercept
    "1|team": bmb.Prior("Normal", mu=0, sigma=bmb.Prior("HalfNormal", sigma=1)),      # CATEGORICAL
    "1|player": bmb.Prior("Normal", mu=0, sigma=bmb.Prior("HalfNormal", sigma=1)),    # CATEGORICAL
}

formula_A = """
goal ~
    C(body_part, Treatment(reference="Right Foot")) +
    C(shot_type, Treatment(reference="Open Play")) +
    C(technique, Treatment(reference="Normal")) +
    C(play_pattern, Treatment(reference="Regular Play")) +
    first_time +
    one_on_one +
    under_pressure +
    bs(distance, df=5) +
    bs(angle, df=5) +
    (1 | team) +
    (1 | player)
"""

model_A = bmb.Model(
    formula_A,
    data=df,
    family="bernoulli",
    priors=priors_A,
    auto_scale=False
)

# Model B: non-hierarchical model
priors_B = {
    # Fixed linear terms
    "Intercept": bmb.Prior("Normal", mu=0, sigma=1.5),
    "C(body_part, Treatment(reference=\"Right Foot\"))": bmb.Prior("Normal", mu=0, sigma=1),       # CATEGORICAL
    "C(shot_type, Treatment(reference=\"Open Play\"))": bmb.Prior("Normal", mu=0, sigma=1),        # CATEGORICAL
    "C(technique, Treatment(reference=\"Normal\"))": bmb.Prior("Normal", mu=0, sigma=1),           # CATEGORICAL
    "C(play_pattern, Treatment(reference=\"Regular Play\"))": bmb.Prior("Normal", mu=0, sigma=1),  # CATEGORICAL
    "first_time": bmb.Prior("Normal", mu=0, sigma=1),      # NUMERICAL
    "one_on_one": bmb.Prior("Normal", mu=0, sigma=1),      # NUMERICAL
    "under_pressure": bmb.Prior("Normal", mu=0, sigma=1),  # NUMERICAL

    # fixed nonlinear (B-spline) terms
    "bs(distance, df=5)": bmb.Prior("Normal", mu=0, sigma=1.5),  # NUMERICAL
    "bs(angle, df=5)": bmb.Prior("Normal", mu=0, sigma=1.5),     # NUMERICAL
}

formula_B = """
goal ~
    C(body_part, Treatment(reference="Right Foot")) +
    C(shot_type, Treatment(reference="Open Play")) +
    C(technique, Treatment(reference="Normal")) +
    C(play_pattern, Treatment(reference="Regular Play")) +
    first_time +
    one_on_one +
    under_pressure +
    bs(distance, df=5) +
    bs(angle, df=5)
"""

model_B = bmb.Model(
    formula_B,
    data=df,
    family="bernoulli",
    priors=priors_B,
    auto_scale=False
)

idata = model_A.fit(
    nuts={"target_accept": 0.9},
    random_seed=seed,
    idata_kwargs={"log_likelihood": True}
)

idata.to_netcdf("models/model_A.nc")

idata = model_B.fit(
    nuts={"target_accept": 0.9},
    random_seed=seed,
    idata_kwargs={"log_likelihood": True}
)

idata.to_netcdf("models/model_B.nc")

