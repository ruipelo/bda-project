import bambi as bmb
import pandas as pd

df = pd.read_csv('data/processed/shots.csv')
seed = 42

def make_priors_A(fixed_sd=1.0, spline_sd=1.5, group_sd=1.0):

    return {
        "Intercept": bmb.Prior("Normal", mu=0, sigma=1.5),

        "C(body_part, Treatment(reference=\"Right Foot\"))":
            bmb.Prior("Normal", mu=0, sigma=fixed_sd),

        "C(shot_type, Treatment(reference=\"Open Play\"))":
            bmb.Prior("Normal", mu=0, sigma=fixed_sd),

        "C(technique, Treatment(reference=\"Normal\"))":
            bmb.Prior("Normal", mu=0, sigma=fixed_sd),

        "C(play_pattern, Treatment(reference=\"Regular Play\"))":
            bmb.Prior("Normal", mu=0, sigma=fixed_sd),

        "first_time": bmb.Prior("Normal", mu=0, sigma=fixed_sd),
        "one_on_one": bmb.Prior("Normal", mu=0, sigma=fixed_sd),
        "under_pressure": bmb.Prior("Normal", mu=0, sigma=fixed_sd),

        "bs(distance, df=5)":
            bmb.Prior("Normal", mu=0, sigma=spline_sd),

        "bs(angle, df=5)":
            bmb.Prior("Normal", mu=0, sigma=spline_sd),

        "1|team": bmb.Prior(
            "Normal", mu=0,
            sigma=bmb.Prior("HalfNormal", sigma=group_sd)
        ),

        "1|player": bmb.Prior(
            "Normal", mu=0,
            sigma=bmb.Prior("HalfNormal", sigma=group_sd)
        )
    }

prior_scenarios = {
    "restrictive": make_priors_A(
        fixed_sd=0.5,
        spline_sd=0.75,
        group_sd=0.5
    ),

    "baseline": make_priors_A(
        fixed_sd=1.0,
        spline_sd=1.5,
        group_sd=1.0
    ),

    "diffuse": make_priors_A(
        fixed_sd=2.0,
        spline_sd=3.0,
        group_sd=2.0
    )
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

sensitivity_results = {}

for name, priors in prior_scenarios.items():

    model = bmb.Model(
        formula_A,
        data=df,
        family="bernoulli",
        priors=priors,
        auto_scale=False
    )

    sensitivity_results[name] = model.fit(
        draws=2000,
        tune=1000,
        chains=4,
        nuts={"target_accept": 0.9},
        random_seed=seed,
        idata_kwargs={"log_likelihood": True}
    )

    model.compute_log_prior(sensitivity_results[name])

    # Save complete InferenceData
    sensitivity_results[name].to_netcdf(
        f"models/sensitivity/model_A_{name}.nc"
    )