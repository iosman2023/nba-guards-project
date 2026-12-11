# What Makes NBA Guards Score and Win?

Ibrahim Osman · CSE 163 Section AF · Autumn 2026

This project uses ten seasons of NBA data (2015 to 2024) from Basketball-Reference
to study point guards and shooting guards. It answers four questions: which stat
goes most with scoring, whether better shooting guards help teams win, whether
guards now get more of their points from three pointers, and whether guards on
winning teams take better care of the ball. The full write-up is in the report.

## Setup

You need Python 3.10 or newer and these libraries:

```
pip install pandas matplotlib seaborn scipy requests lxml
```

`requests` and `lxml` are only needed if you want to download the data again.

## Files

| File | What it does |
|---|---|
| `download_data.py` | Downloads the per-game stats, advanced stats and standings tables for 2015 to 2024 from Basketball-Reference and saves each one as a CSV in `data/`. |
| `nba_data.py` | Loads, cleans and merges the three tables. Imported by the other files; it does not run on its own. |
| `analysis.py` | **Main program.** Runs the statistical test for each research question, prints the results and saves one plot per question in `results/`. |
| `eda.py` | Exploratory data analysis. Prints dataset sizes, missing data and summaries, and saves plots in `plots/`. |
| `test_nba_data.py` | Tests the cleaning and merging functions in `nba_data.py`. |
| `test_analysis.py` | Tests the functions in `analysis.py`. |
| `test_files/` | Small hand-made CSV files used by `test_nba_data.py`. |
| `data/` | The 30 downloaded CSV files (3 tables for each of 10 seasons). |

## How to run

Run every command from the root folder of this repository.

1. **Get the data.** The CSV files are already in `data/`, so you can skip this
   step. To download them again, run `python download_data.py`. It waits a few
   seconds between requests to respect the site's rate limit, so it takes about
   two minutes.
2. **Run the tests** to check that the code works:
   ```
   python test_nba_data.py
   python test_analysis.py
   ```
   Each one prints `All tests passed!`.
3. **Reproduce the results** in the report:
   ```
   python analysis.py
   ```
   This prints the result of each test and saves the four results plots
   (Figures 3 to 6 in the report) in `results/`.
4. **Reproduce the EDA** (optional):
   ```
   python eda.py
   ```
   This prints the summaries and saves the EDA plots (Figures 1 and 2 in the
   report) in `plots/`.

If `python` does not work on your computer, use `python3` instead.
