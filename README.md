# A/B testing projects

Every project in this repository is an A/B test analysis and each analyzes a real-life or practice experiment, checks the data, tests whether the change made a difference, and turns the result into a business recommendation.

## What is A/B testing?

An A/B test is simply how a company investigates whether a change that was implemented actually made a difference and this could be either negative or positive. These changes range from redesigning a page, email campaigns to advertisements. 
To go about this testing, users are split at random into two groups. One group which named the control gets the current version, while the other which is the treatment group gets the new version. Mainly because the split is randomized, the two groups are alike in every way except the change recorded. Consequently, if the treatment group behaves differently, then the difference can be attributed to the change.

## Projects
These are the projects that are have been worked on thus far,

| Project | Question | Main test | Result |
|---|---|---|---|
| [Landing page A/B test](landing-page-ab-test/) | Does a new landing page get more visitors to buy, and bring in more money? | Two-proportion z-test, Welch's t-test | New page: +6.08 pp conversion and more revenue per visitor |
| [Marketing ad vs PSA](marketing-ad-ab-test/) | Do adverts cause people to buy, or would they have bought anyway? | Two-proportion z-test | Ads: +0.77 pp conversion, about 30% of the ad group's sales caused by the ad |

Each project folder has been equipped with its own README which entails the entirety of the analysis carried out, the subsequent results and limitations. The dataset and its source are also provided for each project.

## Approach

Essentially each project in the repository follows the same steps:

1. Data checks: missing values, duplicates, and users shown the wrong version.
2. Exploratory analysis: how the groups compare, and whether the result holds for different types of users.
3. Sample ratio mismatch (SRM) check: a chi-square test that the group split matches the plan. If it doesn't, something went wrong with the assignment.
4. Power analysis: checking the sample is big enough to detect a change worth acting on.
5. Hypothesis test: a two-sided two-proportion z-test for yes/no outcomes such as buying, and Welch's t-test for amounts such as revenue.
6. Confidence interval: the range the true difference probably sits in.
7. Business impact: how many extra sales or how much extra revenue the change caused.
8. Conclusion and limitations.

## Folder layout

```
├── README.md
├── landing-page-ab-test/
│   ├── README.md
│   ├── landing_page.csv
│   ├── landing_page_AB.ipynb
│   └── landing_page_AB.py
└── marketing-ad-ab-test/
    ├── README.md
    ├── marketing.csv
    ├── marketing_AB.ipynb
    └── marketing_AB.py
```

Each project has two versions of the analysis:

- `.ipynb` notebook: the full analysis with explanations, tables and charts. Start here.
- `.py` script: the same code with no notes or outputs, for anyone who just wants the code.

## Tools

Python, pandas, NumPy, Matplotlib, SciPy, statsmodels, Jupyter.

## How to run

1. Clone the repository.
2. Install the libraries: `pip install pandas numpy matplotlib scipy statsmodels jupyter`
3. Import the datasets
4. Open the notebook and click Run All.
