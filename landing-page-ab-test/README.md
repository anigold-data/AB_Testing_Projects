# Landing page A/B test with customer details

Does a new landing page get more visitors to buy than the old one, and does it bring in more money?

## The experiment

Visitors to a website were split at random into two groups:

- Control: shown the old landing page (`old_page`)
- Treatment: shown the new landing page (`new_page`)

For each visitor we know whether they bought, how much they spent, and some details about them (age, gender, country, device, time on site and pages viewed). That makes it possible to check whether the new page works for every type of customer, not just on average.

## Dataset

- Source: Kaggle, https://www.kaggle.com/datasets/aadbutt/ab-testing
- 294,478 visitors, one row per visitor
- File used: `landing_page.csv`

| Column | What it holds |
|---|---|
| `user_id` | Visitor ID |
| `timestamp` | When they visited |
| `group` | `control` or `treatment` |
| `landing_page` | `old_page` or `new_page` |
| `converted` | 1 if they bought, 0 if not |
| `age`, `gender`, `location` | Who the visitor is |
| `session_duration` | Minutes on the site |
| `pages_visited` | Pages viewed |
| `device_type` | Desktop, Mobile or Tablet |
| `purchase_amount` | Amount spent (0 if they didn't buy) |

## What I did

1. Data checks: missing values, duplicate visitors, visitors shown the wrong page, and how long the test ran.
2. Exploratory analysis: conversion by device, country, gender, age and session length, plus checks that the two groups look alike.
3. Sample ratio mismatch (SRM) check: a chi-square test that the split is close to the planned 50/50.
4. Power analysis: checked the sample was big enough to detect a 1 percentage point change.
5. Two-sided two-proportion z-test on conversion, with a 95% Newcomb confidence interval.
6. Welch's t-test on revenue per visitor, to see whether more buyers also meant more money.
7. Business impact: extra sales and extra revenue caused by the new page.

## Results

| | Old page | New page |
|---|---|---|
| Conversion rate | 11.87% | 17.95% |
| Revenue per visitor | 4.45 | 6.76 |
| Average order (buyers only) | 37.50 | 37.68 |

- The new page converted 6.08 percentage points more visitors, about 51% more buyers.
- p < 0.001, and the 95% confidence interval for the difference is +5.82 to +6.33 pp, so we reject the null hypothesis.
- Revenue per visitor also rose significantly (Welch's t-test, p < 0.001). The average order stayed the same, so the extra money came from more people buying, not from bigger orders.
- About 8,966 extra sales (34% of the new page's sales) and 340,923 in extra revenue came from the new page.
- The improvement was about the same on every device, in every country and for every age group and gender.
- The SRM check passed (p = 0.25).

**Recommendation:** switch all visitors to the new page.

## Limitations

- The data looks synthetic. The test ran for two years, the new page improved conversion by almost exactly the same amount for every type of customer, and there's a spike of visitors at exactly age 18. It looks really perfect and skeptical because real test data is rarely this clean.
- The test ran far too long. Real A/B tests usually run for a few weeks. Over two years, the website, prices and customers would all change.
- No cost data, so the return on building the new page can't be calculated.

## Files

| File | What it is |
|---|---|
| `landing_page_AB.ipynb` | The full analysis with notes, tables and charts |
| `landing_page.csv` | The dataset |
| `landing_page_AB.py` | The same code without the notes and outputs |

## How to run it

1. Install the libraries: `pip install pandas numpy matplotlib scipy statsmodels jupyter`
2. Open `landing_page_AB.ipynb` in Jupyter and click Run All, or run `python landing_page_AB.py`.
