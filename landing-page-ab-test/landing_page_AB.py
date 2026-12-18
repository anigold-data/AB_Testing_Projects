import math

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import chisquare, ttest_ind
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import (
    confint_proportions_2indep,
    proportion_effectsize,
    proportions_ztest,
)

# One colour per page, used the same way in every chart
COLORS = {"old_page": "#257de0", "new_page": "#f47230"}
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


df = pd.read_csv("AB Testing Data.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])
df["date"] = df["timestamp"].dt.date
df["hour"] = df["timestamp"].dt.hour
print(df.head(10))


def data_prep(data, name):
    line = "\n" + "*" * 80
    print(f"Dataset: {name}")
    print(line, "\nDataset description:\n", data.describe())
    print(line, "\nDataset information:")
    data.info()
    print(line, "\nFully duplicated rows:", data.duplicated().sum())
    print("Duplicated user id values:", data["user_id"].duplicated().sum())
    print(line, "\nMissing values:\n", data.isnull().sum())
    print(line, "\nShape:", data.shape)


data_prep(df, "Customer A/B Test")


# Did everyone see the page their group was meant to see?
print(pd.crosstab(df["group"], df["landing_page"]))


# How long did the test run?
start, end = df["timestamp"].min(), df["timestamp"].max()
print(f"Test start: {start:%d %b %Y}")
print(f"Test end:   {end:%d %b %Y}")
print(f"Duration:   {(end - start).days} days")


buyers = df[df["converted"] == 1]

print(f"Mean session duration:   {df['session_duration'].mean():.2f} mins")
print(f"Median session duration: {df['session_duration'].median():.2f} mins")
print(f"Mean pages visited:      {df['pages_visited'].mean():.1f}")
print(f"Median pages visited:    {df['pages_visited'].median():.0f}")
print(f"Largest single purchase: {df['purchase_amount'].max():.2f}")
print(f"Average spend per visitor (including non-buyers): {df['purchase_amount'].mean():.2f}")
print(f"Average spend per buyer:                          {buyers['purchase_amount'].mean():.2f}")

peak_hr = buyers["hour"].mode()[0]
print(f"Hour with the most purchases: {peak_hr % 12 or 12}{'am' if peak_hr < 12 else 'pm'}")


def conv_by(column):
    table = df.pivot_table(index=column, columns="landing_page", values="converted",
                           aggfunc="mean", observed=False) * 100
    table["difference (pp)"] = table["new_page"] - table["old_page"]
    return table.round(2)


print(conv_by("device_type"))
print(conv_by("location"))
print(conv_by("gender"))


age_bin_edges = [17, 20, 25, 30, 35, 40, 45, 50, 55, 60, np.inf]
age_labels = ["18-20", "21-25", "26-30", "31-35", "36-40", "41-45", "46-50", "51-55", "56-60", "61+"]
df["age_bucket"] = pd.cut(df["age"], bins=age_bin_edges, labels=age_labels)

sess_bin_edges = [0, 2, 4, 6, 8, 10, 12, 14]
sess_labels = ["0-2", "2-4", "4-6", "6-8", "8-10", "10-12", "12-14"]
df["sess_bucket"] = pd.cut(df["session_duration"], bins=sess_bin_edges, labels=sess_labels)

age_conv = conv_by("age_bucket")
sess_conv = conv_by("sess_bucket")
print(age_conv)
print(sess_conv)

fig, axes = plt.subplots(1, 2, figsize=(12, 3.8))
for ax, table, labels, xlabel, title in [
    (axes[0], age_conv, age_labels, "Age group", "Conversion rate by age group"),
    (axes[1], sess_conv, sess_labels, "Session duration (minutes)", "Conversion rate by session length"),
]:
    x = np.arange(len(labels))
    ax.plot(x, table["old_page"], marker="o", markersize=6, linewidth=2, color=COLORS["old_page"], label="old page")
    ax.plot(x, table["new_page"], marker="s", markersize=6, linewidth=2, color=COLORS["new_page"], label="new page")
    ax.set_xticks(x, labels)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Conversion rate (%)")
    ax.set_ylim(0, None)
    ax.set_title(title)
    ax.legend(loc="lower right")

plt.tight_layout()
plt.show()


fig, axes = plt.subplots(1, 3, figsize=(14, 3.6))

for page in ["old_page", "new_page"]:
    group = df[df["landing_page"] == page]
    axes[0].hist(group["pages_visited"], bins=np.arange(1, 20), histtype="step", linewidth=2,
                 color=COLORS[page], label=page, density=True)
    axes[1].hist(group["age"], bins=np.arange(18, 70, 2), histtype="step", linewidth=2,
                 color=COLORS[page], label=page, density=True)
    axes[2].hist(group.loc[group["converted"] == 1, "purchase_amount"], bins=np.arange(0, 280, 10),
                 histtype="step", linewidth=2, color=COLORS[page], label=page, density=True)

axes[0].set_xlabel("Pages visited")
axes[0].set_title("Pages visited")
axes[1].set_xlabel("Age")
axes[1].set_title("Age")
axes[2].set_xlabel("Purchase amount (buyers only)")
axes[2].set_title("Amount spent by buyers")
for ax in axes:
    ax.set_ylabel("Share of visitors in the group")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper right")

plt.tight_layout()
plt.show()


observed = df["landing_page"].value_counts().sort_index()
expected = np.repeat(len(df) / 2, 2)
_, srm_p = chisquare(f_obs=observed, f_exp=expected)
print(observed.to_dict())
print(f"SRM p-value: {srm_p:.4f} -> {'SRM check FAILED (p < 0.01)' if srm_p < 0.01 else 'SRM check passed'}")


control = df[df["group"] == "control"]
treatment = df[df["group"] == "treatment"]

baseline = control["converted"].mean()
target = baseline + 0.01
ratio = len(treatment) / len(control)
alpha = 0.05
power = 0.80

required_n = NormalIndPower().solve_power(
    effect_size=proportion_effectsize(target, baseline),
    ratio=ratio, alpha=alpha, power=power, alternative="two-sided",
)
required_control = math.ceil(required_n)
required_treatment = math.ceil(required_control * ratio)

h = NormalIndPower().solve_power(
    nobs1=len(control), alpha=alpha, ratio=ratio, power=power, alternative="two-sided",
)
p_detectable = np.sin(np.arcsin(np.sqrt(baseline)) + h / 2) ** 2

print(f"Baseline (old_page) conversion rate: {baseline:.2%}")
print(f"Smallest detectable change: {(p_detectable - baseline) * 100:.2f} percentage points")

print(pd.DataFrame({
    "actual_size": [len(control), len(treatment)],
    "required_size": [required_control, required_treatment],
}, index=["old_page", "new_page"]))


x_a, x_b = control["converted"].sum(), treatment["converted"].sum()
n_a, n_b = len(control), len(treatment)
p_a, p_b = x_a / n_a, x_b / n_b
absolute_diff = p_b - p_a
relative_diff = absolute_diff / p_a

z_stat, p_value = proportions_ztest(count=[x_b, x_a], nobs=[n_b, n_a], alternative="two-sided")

print(f"Control (old_page) conversion rate:   {p_a:.2%} ({x_a:,} of {n_a:,})")
print(f"Treatment (new_page) conversion rate: {p_b:.2%} ({x_b:,} of {n_b:,})")
print(f"Absolute difference: {absolute_diff * 100:+.2f} pp")
print(f"Relative difference: {relative_diff:+.2%}")
print(f"Z-statistic: {z_stat:.2f}")
print("P-value: < 0.001" if p_value < 0.001 else f"P-value: {p_value:.4f}")


low, high = confint_proportions_2indep(
    count1=x_b, nobs1=n_b, count2=x_a, nobs2=n_a,
    method="newcomb", compare="diff", alpha=0.05,
)
print(f"95% CI for (new page - old page): {low * 100:+.2f} pp to {high * 100:+.2f} pp")

if p_value < alpha:
    print("p < 0.05: reject H0. The new landing page made a difference.")
else:
    print("p >= 0.05: fail to reject H0. No evidence the new landing page made a difference.")


fig, ax = plt.subplots(figsize=(6, 3.8))
for i, (page, grp) in enumerate([("old_page", control), ("new_page", treatment)]):
    p, n = grp["converted"].mean(), len(grp)
    err = 1.96 * math.sqrt(p * (1 - p) / n) * 100
    ax.bar(i, p * 100, width=0.5, color=COLORS[page])
    ax.errorbar(i, p * 100, yerr=err, color=INK, capsize=6, linewidth=1.5)
    ax.text(i, p * 100 / 2, f"{p:.2%}", ha="center", color="white", fontsize=11, fontweight="bold")
ax.set_xticks([0, 1], ["old page (control)", "new page (treatment)"])
ax.set_ylabel("Conversion rate (%)")
ax.set_title("Conversion rate by page, with 95% CIs")
ax.grid(axis="x", visible=False)
plt.tight_layout()
plt.show()


rev_old = control["purchase_amount"]
rev_new = treatment["purchase_amount"]

t_stat, p_rev = ttest_ind(rev_new, rev_old, equal_var=False)

print(pd.DataFrame({
    "revenue per visitor": [rev_old.mean(), rev_new.mean()],
    "conversion rate (%)": [p_a * 100, p_b * 100],
    "average order (buyers only)": [rev_old[rev_old > 0].mean(), rev_new[rev_new > 0].mean()],
}, index=["old_page", "new_page"]).round(2))

print(f"Difference in revenue per visitor: {rev_new.mean() - rev_old.mean():+.2f}")
print("Welch's t-test p-value: < 0.001" if p_rev < 0.001 else f"Welch's t-test p-value: {p_rev:.4f}")


expected_conversions = p_a * n_b
incremental_conversions = x_b - expected_conversions
incremental_revenue = (rev_new.mean() - rev_old.mean()) * n_b

print(f"Sales on the new page:                       {x_b:,}")
print(f"Sales expected if they saw the old page:  {expected_conversions:,.0f}")
print(f"Extra sales caused by the new page:          {incremental_conversions:,.0f} "
      f"({incremental_conversions / x_b:.0%} of new-page sales)")
print(f"Extra revenue caused by the new page:        {incremental_revenue:,.0f}")
