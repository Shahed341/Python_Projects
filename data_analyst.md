# `data_analyst`

> Back to [README](README.md)

## Overview

A practice project in correlation analysis. Using a movie dataset, it asks which
factors go along with how much a film earns at the box office (gross revenue).

It follows the tutorial
[Data Analyst Portfolio Project | Correlation in Python](https://www.youtube.com/watch?v=iPYVYBtUTyE)
(Alex The Analyst, project 4 of 4). It also fixes the steps that break with the current
dataset and libraries, and one flaw in the statistics.

## Question

Which columns (budget, votes, score, runtime, company, country, genre and so on)
are most strongly related to a movie's **gross** revenue?

## Dataset

- **Source:** Kaggle movie dataset (`movies.csv`), as used in the video
- **Size:** _Placeholder: rows × columns after loading_
- **Key columns:** `name`, `rating`, `genre`, `year`, `released`, `score`, `votes`,
  `director`, `writer`, `star`, `country`, `budget`, `gross`, `company`, `runtime`

## Tech stack

- Python, Jupyter Notebook (from Anaconda)
- pandas, NumPy
- seaborn, matplotlib
- SciPy (for the ANOVA step)

## Steps

### 1. Setup (video 0:58)

- [ ] Install Anaconda and open Jupyter Notebook
- [ ] Import the libraries and load the data

```python
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

plt.style.use("ggplot")
df = pd.read_csv("movies.csv")
```

### 2. Cleaning (video 8:43)

- [ ] Check missing values per column
- [ ] Drop rows with missing values. The Kaggle file has changed since the video
      and now has gaps, so do this **before** changing types.
- [ ] Change `budget` and `gross` to integers
- [ ] Get the correct year from `released`. The date format has changed too, so use
      a regex instead of the video's method.
- [ ] Check for duplicates

```python
for col in df.columns:
    print(f"{col}: {df[col].isnull().mean():.1%} missing")

df = df.dropna()

df["budget"] = df["budget"].astype("int64")
df["gross"] = df["gross"].astype("int64")

df["year_correct"] = df["released"].str.extract(r"(\d{4})")[0].astype(int)

df = df.drop_duplicates()
df = df.sort_values(by="gross", ascending=False)
```

### 3. Correlation (video 25:08)

- [ ] Scatter plot: budget against gross
- [ ] Regression plot: budget against gross
- [ ] Compare the Pearson, Kendall and Spearman methods
- [ ] Draw a correlation heatmap

Newer pandas needs `numeric_only=True` in `df.corr()`.

```python
plt.scatter(x=df["budget"], y=df["gross"])
plt.title("Budget vs Gross")
plt.xlabel("Budget")
plt.ylabel("Gross")
plt.show()

sns.regplot(x="budget", y="gross", data=df,
            scatter_kws={"color": "red"}, line_kws={"color": "blue"})

for method in ["pearson", "kendall", "spearman"]:
    print(method, df.corr(method=method, numeric_only=True)["gross"].round(2), sep="\n")

corr = df.corr(numeric_only=True)
sns.heatmap(corr, annot=True)
plt.title("Correlation matrix (numeric columns)")
plt.show()
```

### 4. Text columns (video, about 40 min on)

The video turns text columns (company, country, genre and so on) into number codes
and puts them in the correlation matrix. **Don't trust those numbers.** The codes are
arbitrary labels: "Warner Bros = 3, Paramount = 7" has no order. So a correlation
with them means almost nothing, and the video's "company doesn't matter" conclusion
isn't supported.

- [ ] (Optional) Follow the video's encoding to see what it does, but mark the result as unreliable
- [ ] **Do instead:** compare average gross across groups

```python
# Average and median gross by company (top 15 by film count)
top = df["company"].value_counts().head(15).index
by_company = (df[df["company"].isin(top)]
              .groupby("company")["gross"]
              .agg(["count", "mean", "median"])
              .sort_values("median", ascending=False))
print(by_company)

sns.boxplot(data=df[df["company"].isin(top)], x="gross", y="company")
plt.xscale("log")
plt.show()

# One-way ANOVA: do the companies' mean gross values differ?
from scipy import stats
groups = [g["gross"].values for _, g in df[df["company"].isin(top)].groupby("company")]
print(stats.f_oneway(*groups))
```

Gross is heavily skewed, so also try the test on `np.log(df["gross"])`, or use
`stats.kruskal` (it doesn't assume normal data).

### 5. GitHub (video 54:21)

- [ ] Clear or shrink the notebook's output so the file stays small
- [ ] Commit the notebook and this doc to the `data_analyst` branch

## How to run

```bash
git checkout data_analyst
pip install pandas numpy seaborn matplotlib scipy jupyter
jupyter notebook
```

Put `movies.csv` next to the notebook before running it.

## Results

| Factor | Correlation with gross | Video's value |
|--------|------------------------|---------------|
| Budget | _Placeholder_ | about 0.71 |
| Votes  | _Placeholder_ | about 0.66 |
| Score  | _Placeholder_ | — |
| Runtime | _Placeholder_ | — |

**Company (group comparison):** _Placeholder: ANOVA / Kruskal result and what it means._

**Conclusion:** _Placeholder_

## Next steps

- [ ] Repeat the group comparison for `genre`, `country` and `rating`
- [ ] Adjust budget and gross for inflation, then check whether the results change
- [ ] Try a simple regression model that predicts gross from budget, votes and company
