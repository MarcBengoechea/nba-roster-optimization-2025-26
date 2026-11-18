# NBA Lineup Optimizer

Which starting five gives the most on-court impact per dollar? This project combines regression analysis and linear programming (Excel Solver) to build the best possible NBA starting lineup (2 Guards, 2 Forwards, 1 Center) for the 2025-26 season under different salary-cap constraints, and presents the results in a Power BI dashboard.

> Key result: with a $75M budget (only 35.29% of the unconstrained optimum's cost), the optimized lineup still retains 83.69% of the maximum achievable PIE.

foto dashboard

## Table of Contents

1. [Project Overview](#project-overview)
2. [Repository Structure](#repository-structure)
3. [Data Collection](#data-collection)
4. [Data Cleaning](#data-cleaning)
5. [Methodology](#methodology)
6. [Results](#results)
7. [Limitations](#limitations)
8. [How to Reproduce](#how-to-reproduce)
9. [Tech Stack](#tech-stack)
10. [Data Sources and Disclaimer](#data-sources-and-disclaimer)

## Project Overview

NBA contracts do not scale linearly with performance: a $50M player does not produce ten times the impact of a $5M player. This project quantifies that gap to answer two questions:

1. Which players over- or under-perform relative to what they are paid?
2. Given a salary budget, which legal starting five maximizes performance?

Data collection is done in Python; the whole model (cleaning, regression and optimization) is implemented in Excel; Power BI is used for visualization.

## Repository Structure

```
nba-lineup-optimizer/
├── README.md
├── LICENSE
├── requirements.txt
├── scripts/
│   └── fetch_nba_stats.py            # Pulls player stats from the NBA API
├── data/
│   ├── README.md                     # Data dictionary
│   └── nba_raw_data.xlsx             # Raw stats and salaries, unmodified
├── model/
│   └── nba_lineup_optimizer.xlsx     # Cleaning, VOE model and Solver scenarios
├── dashboard/
│   └── nba_lineup_dashboard.pbix     # Power BI report
└── docs/
    ├── methodology.md                # Detailed methodology
    └── img/
        ├── dashboard_preview.png
        ├── solver_architecture.png
        └── value_over_expected_model.png
```

## Data Collection

Player statistics for 582 players are retrieved from the official NBA API with a Python script:

```bash
pip install -r requirements.txt
python scripts/fetch_nba_stats.py
```

Salary data for the 2025-26 season comes from: NBA-Salary-PER-2025-26 (from https://github.com/joker7216/NBA-Salary-PER-2025-26/tree/main) and HoopsHype: https://hoopshype.com.

Both datasets are stored unmodified in `data/nba_salaries.csv` and `data/nba_stats_25-26.csv`. 

## Data Cleaning

- Joined stats and salaries with an `XLOOKUP` wrapped in `TRIM` and `SUBSTITUTE` to remove invisible non-breaking spaces (`CHAR(160)`) that broke name matching.
- Excluded matches that returned a salary of 0 caused by failed lookups.
- Manually added 13 players missing from the salary source (late signings and Two-Way contracts).
- Rotation filter: Kept only players with ≥ 25 games played and ≥ 10 minutes per game, leaving 340 players. This prevents low-minute players from distorting the averages.

## Methodology

### 1. Performance metric: PIE (Player Impact Estimate)

PIE is an official NBA metric that estimates the share of all game events (points, rebounds, assists, steals, blocks, turnovers, missed shots) a player is responsible for while on the court.

Why not Plus/Minus (+/-)? It depends heavily on team quality: a good player on a bad team looks worse than an average player on a great one. PIE isolates individual contribution, which makes the comparison with salary fairer.

### 2. Value Over Expected (VOE)

- Why not `PIE / Salary`? Dividing by a very small number inflates the ratio, so minimum-salary players always top the ranking.
- Cost per minute: `Salary / Total Minutes Played`.
- Log transform: `LN(Cost per minute)` flattens the salary curve and models the diminishing returns of expensive contracts.
- Regression: `FORECAST.LINEAR` fits a line of PIE against `LN(Cost per minute)`, giving the *expected PIE* for a given pay level.
- Value (residual):

  ```
  Value = PIE_actual − PIE_expected
  ```

  `Value > 0` means the player produces more than their salary predicts (bargain). `Value < 0` means overpaid relative to production.

![Value Over Expected model](docs/img/value_over_expected_model.png)

### 3. Lineup optimization (linear programming)

Solved with Excel Solver using binary decision variables.

| Component | Definition |
|---|---|
| Decision variable | `SEL_i ∈ {0, 1}` for every eligible player |
| Positional constraints | Exactly 2 Guards, 2 Forwards, 1 Center |
| Hybrid positions | Cross-constraints for G-F and F-C players so nobody is counted twice |
| Budget constraint | `Σ(Salary_i · SEL_i) ≤ Cap` |
| Objective | Maximize cumulative PIE (no-cap scenario) or cumulative Value (capped scenarios) |

Scenarios: **no cap**, **Salary Cap**, **$105M** and **$75M**.

![Solver architecture](docs/img/solver_architecture.png)

See [`docs/methodology.md`](docs/methodology.md) for the full details.

## Results

Unconstrained optimum (maximizing raw PIE): Giannis Antetokounmpo, Nikola Jokić, Victor Wembanyama, Shai Gilgeous-Alexander and Luka Dončić.

- Cumulative PIE: 1.030
- Total salary: $211.39M (far above any realistic cap)

Capped scenarios: The Solver gravitates toward a recognizable structure: young or cheap centers (Victor Wembanyama, Jalen Duren, Robert Williams III), one superstar who justifies a near-max contract (Shai Gilgeous-Alexander), and low-cost efficient guards (T.J. McConnell, Jordan Miller).

| Scenario | Salary spent | % of optimal cost | PIE retained |
|---|---|---|---|
| No cap | $211.39M | 100.00% | 100.00% (PIE 1.030) |
| $154.647.000 | $119.96M | 56.75% | 91.65% |
| $100M | $84.16M | 39,81% | 87.96% |
| $75M | $74.59M | 35.29% | 83.69% (PIE 0.862) |

Takeaway: Cutting the budget by almost two thirds costs less than 17% of the lineup's performance, which shows how strongly NBA salaries exhibit diminishing returns.

## Limitations

- Single season: One season of PIE is noisy; no multi-year smoothing is applied.
- Additive lineups: PIE is summed across players, ignoring spacing, role overlap and positional synergy.
- Salary is not market price: Rookie-scale and Two-Way contracts are structurally cheap and are favoured by the model by construction.
- Linear fit on a log scale: The regression assumes one relationship between pay and performance for all players.
- Metric limits: PIE is box-score based and undervalues defensive impact that doesn't appear in the box score.
- Availability ignored: The model does not account for injury risk or minutes load.

## How to Reproduce

1. Clone the repository.
2. *(Optional)* Regenerate the stats: install dependencies with `pip install -r requirements.txt` and run `python scripts/fetch_nba_stats.py`.
3. Open `model/nba_lineup_optimizer.xlsx` in Excel (Microsoft 365 recommended, for `XLOOKUP`).
4. Enable the Solver add-in: *File → Options → Add-ins → Solver Add-in*.
5. Go to the sheet of the scenario you want, check the parameters described in `docs/img/solver_architecture.png`, and run Solve.
6. To explore the results interactively, open `dashboard/nba_lineup_dashboard.pbix` in Power BI Desktop.

## Tech Stack

- **Python** (`nba_api`, `pandas`): data collection
- **Microsoft Excel**: data cleaning, `XLOOKUP`, `FORECAST.LINEAR`, Solver (linear programming)
- **Power BI**: interactive dashboard (regression curve and budget comparators)

## Data Sources and Disclaimer

Player statistics come from the official NBA stats API; salary data comes from _TODO: source_. All data belongs to its respective owners and is included here for educational and portfolio purposes only. This project is not affiliated with or endorsed by the NBA.
