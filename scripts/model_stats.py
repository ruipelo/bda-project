import arviz as az
import numpy as np
import pandas as pd
import re

idataA = az.from_netcdf("models/model_A.nc")
idataB = az.from_netcdf("models/model_B.nc")

for i, model in enumerate([idataA, idataB]):

    letter = ["A","B"][i]

    fixed = az.summary(
        model,
        var_names=["~1|player", "~1|team", "~bs(distance, df=5)", "~bs(angle, df=5)"],       # everything except the 300 player effects
        filter_vars=None,
        ci_prob=0.95
    )

    table = fixed.copy()

    # 1. Combine credible interval bounds (3 decimal places)
    table["95\\% CI"] = [
        f"[{lb:.3f}, {ub:.3f}]"
        for lb, ub in zip(fixed["eti95_lb"], fixed["eti95_ub"])
    ]

    # 2. Remove unwanted columns
    table = table.drop(columns=[
        "eti95_lb",
        "eti95_ub",
        "ess_tail",
        "mcse_sd"
    ])

    # 3. Rename columns
    table = table.rename(columns={
        "mean": "Mean",
        "sd": "SD",
        "ess_bulk": "Bulk ESS",
        "r_hat": r"$\hat{R}$",
        "mcse_mean": "MCSE"
    })

    table = table[
        ["Mean", "SD", "95\\% CI",
        "Bulk ESS", r"$\hat{R}$", "MCSE"]
    ]

    # 4. Identify feature and category
    def format_parameter(name):
        if name == "Intercept":
            return "Model", "Intercept"

        if name.startswith("1|"):
            return "Random effects", name.split("|")[-1].replace("_sigma", "")

        match = re.match(
            r'C\((.*?), Treatment\(reference=".*?"\)\)\[(.*?)\]',
            name
        )

        if match:
            feature, category = match.groups()
            return feature, category

        return "Other predictors", name

    # 5. Build table with separate feature heading rows
    rows = []
    previous_feature = None

    for name, row in table.iterrows():
        feature, category = format_parameter(name)

        if feature != previous_feature:
            rows.append({
                "Parameter": r"\textbf{" + feature.replace("_", r"\_") + "}",
                "Mean": "",
                "SD": "",
                "95\\% CI": "",
                "Bulk ESS": "",
                r"$\hat{R}$": "",
                "MCSE": ""
            })
            previous_feature = feature

        rows.append({
            "Parameter": r"\quad " + category.replace("_", r"\_"),
            **row.to_dict()
        })

    final_table = pd.DataFrame(rows)

    # 6. Export to LaTeX
    latex = final_table.to_latex(
        index=False,
        escape=False,
        caption=f"Posterior summary of model parameters for model $M_{letter}$",
        label=f"tab:{letter}_posterior_summary",
        column_format="lrrrrrr",
        position="htbp",
        float_format="%.3f"
    )

    with open(f"results/posterior_summary_{letter}.tex", "w") as f:
        f.write(latex)
