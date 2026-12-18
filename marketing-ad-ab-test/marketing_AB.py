import math

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch
from scipy.stats import chisquare
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import (
    confint_proportions_2indep,
    proportion_effectsize,
    proportions_ztest,
)

# One colour per group
COLORS = {"psa": "#257de0", "ad": "#f47230"}
INK, INK_2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({
    "figure.dpi": 110,
    "axes.edgecolor": AXIS,
    "axes.labelcolor": INK_2,
    "axes.titlecolor": INK,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "xtick.color": INK_2,
    "ytick.color": INK_2,
    "legend.frameon": False,
    "legend.labelcolor": INK_2,
})


df = pd.read_csv(r"marketing_AB.csv", index_col=[0])

# Turns True/False into 1/0 so conversions can be summed and averaged
bool_cols = df.select_dtypes(include="bool").columns
df[bool_cols] = df[bool_cols].astype(int)

print(df.head(10))


def data_prep(data, name):
    line = "\n" + "*" * 80
    print(f"Dataset: {name}")
    print(line, "\nDataset description:\n", data.describe())
    print(line, "\nDataset information:")
    data.info()
    print(line, "\nFully duplicated rows:", data.duplicated().sum())
    print("Duplicated user id values:", data["user id"].duplicated().sum())
    print(line, "\nMissing values:\n", data.isnull().sum())
    print(line, "\nShape:", data.shape)


data_prep(df, "Marketing A/B Test")


group_sizes = df["test group"].value_counts().sort_index()
group_share = group_sizes / group_sizes.sum()
print(pd.DataFrame({"users": group_sizes, "share": group_share.map("{:.1%}".format)}))

fig, ax = plt.subplots(figsize=(6, 3.2))
bars = ax.bar(group_sizes.index, group_sizes.values, width=0.5,
              color=[COLORS[g] for g in group_sizes.index])
ax.bar_label(bars, labels=[f"{n:,}  ({s:.1%})" for n, s in zip(group_sizes, group_share)],
             padding=3, color=INK)
ax.set_ylim(0, group_sizes.max() * 1.15)
ax.set_ylabel("Users")
ax.set_title("Users per test group")
ax.grid(axis="x", visible=False)
plt.tight_layout()
plt.show()


total_ads = df["total ads"]
peak_hour = df["most ads hour"].mode()[0]

print(f"Median ads seen: {total_ads.median():.0f}")
print(f"Mean ads seen:   {total_ads.mean():.1f}")
print(f"Users who saw no ads at all: {(total_ads == 0).sum():,}")
print(f"Users who saw 100 ads or fewer: {(total_ads <= 100).mean():.1%}")
print(f"Most common peak hour: {peak_hour % 12 or 12}{'am' if peak_hour < 12 else 'pm'}")
print(f"Most common peak day:  {df['most ads day'].mode()[0]}")
print("\nTop 5 users by ads seen:")
print(df.nlargest(5, "total ads"))


fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))

# Left: top 10 users by ads seen, coloured by test group
top_10 = df.nlargest(10, "total ads").iloc[::-1]
axes[0].barh([f"user {u}" for u in top_10["user id"]], top_10["total ads"], height=0.6,
             color=[COLORS[g] for g in top_10["test group"]])
axes[0].legend(handles=[Patch(color=COLORS[g], label=g) for g in ["ad", "psa"]], loc="lower right")
axes[0].set_xlabel("Total ads seen by the user")
axes[0].set_title("Top 10 users by ads seen")
axes[0].grid(axis="y", visible=False)

# Right: how many ads users saw, 0 to 100 shown
bins = np.arange(0, 102, 2)
for g in ["ad", "psa"]:
    axes[1].hist(df.loc[(df["test group"] == g) & (df["total ads"] <= 100), "total ads"],
                 bins=bins, histtype="step", linewidth=2, color=COLORS[g], label=g, density=True)
axes[1].set_ylabel("Share of users in the group")
axes[1].set_xlabel("Total ads seen (0 to 100 shown)")
axes[1].set_title("Most users see only a few ads")
axes[1].grid(axis="x", visible=False)
axes[1].legend()

plt.tight_layout()
plt.show()


bucket_edges = [0, 5, 10, 20, 30, 40, 50, 100, 200, np.inf]
bucket_labels = ["1-5", "6-10", "11-20", "21-30", "31-40", "41-50", "51-100", "101-200", "200+"]
df["ads bucket"] = pd.cut(df["total ads"], bins=bucket_edges, labels=bucket_labels)

conv_by_bucket = df.pivot_table(index="ads bucket", columns="test group",
                                values="converted", aggfunc="mean", observed=False)
print((conv_by_bucket * 100).round(2).rename(columns=lambda c: f"{c} conversion %"))

fig, ax = plt.subplots(figsize=(9, 3.8))
x = np.arange(len(bucket_labels))
ax.plot(x, conv_by_bucket["ad"] * 100, marker="o", markersize=6, linewidth=2, color=COLORS["ad"], label="ad")
ax.plot(x, conv_by_bucket["psa"] * 100, marker="s", markersize=6, linewidth=2, color=COLORS["psa"], label="psa")
ax.set_xticks(x, bucket_labels)
ax.set_xlabel("Total ads seen")
ax.set_ylabel("Conversion rate (%)")
ax.set_title("Conversion rate by number of ads seen")
ax.legend(loc="upper left")
plt.tight_layout()
plt.show()


day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
conv_by_day = df.pivot_table(index="most ads day", columns="test group",
                             values="converted", aggfunc="mean").reindex(day_order)
conv_by_hour = df.pivot_table(index="most ads hour", columns="test group",
                              values="converted", aggfunc="mean")

fig, axes = plt.subplots(1, 2, figsize=(13, 3.8))

# Left: conversion rate by day
x = np.arange(len(day_order))
width = 0.38
axes[0].bar(x - width / 2, conv_by_day["ad"] * 100, width=width, color=COLORS["ad"], label="ad")
axes[0].bar(x + width / 2, conv_by_day["psa"] * 100, width=width, color=COLORS["psa"], label="psa")
axes[0].set_xticks(x, [d[:3] for d in day_order])
axes[0].set_ylabel("Conversion rate (%)")
axes[0].set_title("Conversion rate by peak ad day")
axes[0].grid(axis="x", visible=False)
axes[0].legend()

# Right: conversion rate by hour
for g in ["ad", "psa"]:
    axes[1].plot(conv_by_hour.index, conv_by_hour[g] * 100, marker="o", markersize=4,
                 linewidth=2, color=COLORS[g], label=g)
axes[1].set_xticks(range(0, 24, 3))
axes[1].set_xlabel("Peak ad hour (0 = midnight, 12 = noon)")
axes[1].set_ylabel("Conversion rate (%)")
axes[1].set_title("Conversion rate by peak ad hour")
axes[1].legend()

plt.tight_layout()
plt.show()


observed = df["test group"].value_counts().sort_index()           # ad, psa
expected = [observed.sum() * 0.96, observed.sum() * 0.04]          # planned split, same order
_, srm_p = chisquare(f_obs=observed, f_exp=expected)
print(observed.to_dict())
print(f"SRM p-value: {srm_p:.4f} -> {'SRM check FAILED (p < 0.01)' if srm_p < 0.01 else 'SRM check passed'}")


control = df[df["test group"] == "psa"]
treatment = df[df["test group"] == "ad"]

baseline = control["converted"].mean()
target = baseline + 0.01
ratio = len(treatment) / len(control)

required_n = NormalIndPower().solve_power(
    effect_size=proportion_effectsize(target, baseline),
    alpha=0.05, power=0.80, ratio=ratio, alternative="two-sided",
)
required_control = math.ceil(required_n)
required_treatment = math.ceil(required_control * ratio)

# The smallest change the actual sample could reliably detect
h = NormalIndPower().solve_power(
    nobs1=len(control), alpha=0.05, power=0.80, ratio=ratio, alternative="two-sided",
)
# Cohen's h formula turned round to give the target rate
p_detectable = np.sin(np.arcsin(np.sqrt(baseline)) + h / 2) ** 2

print(f"Baseline (psa) conversion rate: {baseline:.2%}")
print(f"Smallest detectable change: {(p_detectable - baseline) * 100:.2f} percentage points")

print(pd.DataFrame({
    "Actual size": [len(control), len(treatment)],
    "Required size": [required_control, required_treatment],
}, index=["psa", "ad"]))


x_a, n_a = control["converted"].sum(), len(control)
x_b, n_b = treatment["converted"].sum(), len(treatment)
p_a, p_b = x_a / n_a, x_b / n_b
absolute_diff = p_b - p_a
relative_diff = absolute_diff / p_a

z_stat, p_value = proportions_ztest(count=[x_b, x_a], nobs=[n_b, n_a], alternative="two-sided")

print(f"Control (psa) conversion rate:  {p_a:.2%}  ({x_a:,} of {n_a:,})")
print(f"Treatment (ad) conversion rate: {p_b:.2%}  ({x_b:,} of {n_b:,})")
print(f"Absolute difference: {absolute_diff * 100:+.2f} pp")
print(f"Relative difference: {relative_diff:+.2%}")
print(f"Z-statistic: {z_stat:.4f}")
print(f"P-value: {p_value:.2e}")


low, high = confint_proportions_2indep(
    count1=x_b, nobs1=n_b, count2=x_a, nobs2=n_a,
    method="newcomb", compare="diff", alpha=0.05,
)
print(f"95% CI for (ad - psa): {low * 100:+.2f} pp to {high * 100:+.2f} pp")

alpha = 0.05
if p_value < alpha:
    print(f"p = {p_value:.2e} < {alpha}: reject H0. The ads made a difference.")
else:
    print(f"p = {p_value:.2e} >= {alpha}: fail to reject H0. No evidence the ads made a difference.")


groups = [control, treatment]
labels = ["psa (control)", "ad (treatment)"]
colors = [COLORS["psa"], COLORS["ad"]]

# Calculate rates and errors in lists
rates = [g["converted"].mean() * 100 for g in groups]
errors = [1.96 * math.sqrt((r/100) * (1 - r/100) / len(g)) * 100 for r, g in zip(rates, groups)]

fig, ax = plt.subplots(figsize=(6, 3.8))

# Draw both bars and error bars in one line
bars = ax.bar(labels, rates, yerr=errors, width=0.5, color=colors, capsize=6, error_kw={"ecolor": INK, "lw": 1.5})

# Automatically place labels in the center of each bar
ax.bar_label(bars, fmt="%.2f%%", label_type="center", color="white", fontsize=11, fontweight="bold")

ax.set_ylabel("Conversion rate (%)")
ax.set_title(f"Conversion rate by group  (p = {p_value:.1e})")
ax.grid(axis="x", visible=False)
plt.tight_layout()
plt.show()


sales_ad_group = x_b
sales_anyway = p_a * n_b               # what the ad group would have bought at the psa rate
extra_sales = sales_ad_group - sales_anyway

print(f"Sales in the ad group:               {sales_ad_group:,.0f}")
print(f"Expected without ads (at psa rate):  {sales_anyway:,.0f}  ({sales_anyway / sales_ad_group:.0%})")
print(f"Extra sales caused by the ads:       {extra_sales:,.0f}  ({extra_sales / sales_ad_group:.0%})")
