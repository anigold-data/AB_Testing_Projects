# Marketing A/B test: do ads make people buy?

A company wanted to know if its adverts cause people to buy, or if those people would have bought anyway.

## The experiment

588,101 users were split at random into two groups:

- Treatment (`ad`): shown the company's advert.
- Control (`psa`): shown a public service announcement (a non-sales message, such as a charity notice) in the same space.

The PSA group shows how often people buy when they aren't shown the advert. Any extra buying in the ad group is down to the advert.

The split was uneven on purpose: 96% `ad` and 4% `psa`. Every user in the PSA group is a possible lost sale, so companies keep the control group small.

## Dataset

- Source: Kaggle, "Marketing A/B Testing" by Favio Vázquez, https://www.kaggle.com/datasets/faviovaz/marketing-ab-testing
- 588,101 users, one row per user
- File used: `marketing_AB.csv`

| Column | What it holds |
|---|---|
| `user id` | User ID |
| `test group` | `ad` or `psa` |
| `converted` | 1 if they bought, 0 if not |
| `total ads` | How many adverts (or PSAs) they saw |
| `most ads day` | The day of the week they saw the most |
| `most ads hour` | The hour of the day they saw the most (0 to 23) |

## Approach

1. Data checks: missing values and duplicate users.
2. Exploratory analysis: group sizes, how many ads users saw, and conversion rate by number of ads, day and hour.
3. Sample ratio mismatch (SRM) check against an assumed 96/4 plan.
4. Power analysis for an uneven split (24 ad users for every PSA user).
5. Two-sided two-proportion z-test on conversion, with a 95% Newcomb confidence interval.
6. Incremental sales: how many of the ad group's sales were caused by the advert, and how many would have happened anyway.

## Results

| | PSA (control) | Ad (treatment) |
|---|---|---|
| Users | 23,524 | 564,577 |
| Buyers | 420 | 14,423 |
| Conversion rate | 1.79% | 2.55% |

- The advert raised conversion by 0.77 percentage points, about 43% more buyers.
- p = 1.7 × 10⁻¹³, and the 95% confidence interval for the difference is +0.59 to +0.94 pp, so we reject the null hypothesis.
- Of the ad group's 14,423 sales, about 10,080 (70%) would have happened without the advert. About 4,343 (30%) were caused by it.
- Users who saw more ads converted more, but that's only a link. More active users see more ads and are also more likely to buy anyway.

**Recommendation:** keep running the campaign, as long as the profit from the extra 4,343 sales is more than the cost of the ads.

## Limitations

- The planned split isn't documented. The SRM check assumes 96/4, but that number was read from the data itself, so passing the check doesn't prove much.
- No dates, so the test length and any changes over time can't be checked.
- No cost or price data, so the campaign's profit can't be calculated.

## Files

| File | What it is |
|---|---|
| `marketing_AB.ipynb` | The full analysis with notes, tables and charts |
| `marketing.csv` | The dataset |
| `marketing_AB.py` | The same code without the notes and outputs |

## How to run it

1. Install the libraries: `pip install pandas numpy matplotlib scipy statsmodels jupyter`
2. Open `marketing_AB.ipynb` in Jupyter and click Run All, or run `python marketing_AB.py`.
