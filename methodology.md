# Methodology

This document describes the full modeling process behind the NBA Lineup Optimizer: sample construction, performance metric, the Value Over Expected (VOE) model and the lineup optimization. For a high-level summary, see the [main README](../README.md).

## Table of Contents

1. [Problem Statement](#1-problem-statement)
2. [Data and Sample Construction](#2-data-and-sample-construction)
3. [Choice of Performance Metric](#3-choice-of-performance-metric)
4. [Value Over Expected (VOE)](#4-value-over-expected-voe)
5. [Optimization Model](#5-optimization-model)
6. [Scenarios and Results](#6-scenarios-and-results)
7. [Assumptions and Limitations](#7-assumptions-and-limitations)
8. [Future Work](#8-future-work)

## 1. Problem Statement

Given the 2025-26 NBA season, build the best starting lineup (2 Guards, 2 Forwards, 1 Center) under different salary budgets, by measuring each player's production relative to what their salary would predict.

The project answers two questions:

1. Which players produce more than their pay level suggests?
2. For a given budget, which legal lineup maximizes performance?

## 2. Data and Sample Construction

| Step | Description |
|---|---|
| Stats extraction | Season statistics for 582 players pulled from the official NBA API with `scripts/fetch_nba_stats.py`. |
| Salary data | 2025-26 salaries from _TODO: source and retrieval date_. |
| Merge | Stats and salaries joined with `XLOOKUP`, wrapped in `TRIM` and `SUBSTITUTE(…, CHAR(160), " ")` to remove invisible non-breaking spaces that caused name mismatches. |
| Error handling | Rows where the lookup returned a salary of 0 (failed matches) were excluded. |
| Manual additions | 13 players missing from the salary source were added by hand (late signings and Two-Way contracts). |
| Rotation filter | Kept players with ≥ 25 games played and ≥ 10 minutes per game, leaving 340 players. |

Why the rotation filter? Players with very few minutes have extreme and unstable per-minute metrics. Removing them prevents residual players from distorting the regression and the averages.

## 3. Choice of Performance Metric

| Metric | Decision | Reason |
|---|---|---|
| Plus/Minus (+/-) | Rejected | Depends heavily on team quality and teammates: a good player on a weak team is penalized. |
| PIE (Player Impact Estimate) | Chosen | Official NBA metric. Estimates the share of all game events (points, rebounds, assists, steals, blocks, turnovers, missed shots) a player is responsible for while on the court. Isolates individual contribution. |

## 4. Value Over Expected (VOE)

The goal is to detect which players deliver the best return per dollar while avoiding the typical biases of simple ratios.

### 4.1 Why a simple ratio fails

`PIE / Salary` always ranks minimum-salary players first, because dividing by a very small number inflates the ratio regardless of actual production quality.

### 4.2 Diminishing returns and the log transform

In the NBA, returns to salary diminish: a $50M player does not produce ten times the impact of a $5M player. To model this:

```
cost_per_minute = salary / total_minutes_played
x               = LN(cost_per_minute)
```

The natural logarithm flattens the salary curve, so the relationship between pay and performance can be approximated by a straight line.

### 4.3 Regression and residual

A linear regression of PIE against `x` (using `FORECAST.LINEAR` in Excel) gives the expected PIE for any pay level:

```
PIE_expected = FORECAST.LINEAR(x, PIE_range, x_range)
Value        = PIE_actual − PIE_expected
```

| Value | Interpretation |
|---|---|
| `> 0` | The player produces more than their pay predicts (bargain). |
| `< 0` | The player produces less than their pay predicts (overpaid). |

![Value Over Expected model](img/value_over_expected_model.png)

## 5. Optimization Model

Implemented as a binary linear program and solved with Excel Solver.

### 5.1 Decision variables

`SEL_i ∈ {0, 1}` for each of the 340 eligible players (1 = selected).

### 5.2 Constraints

| Constraint | Formulation |
|---|---|
| Lineup size | `Σ SEL_i = 5` |
| Positions | Exactly 2 Guards, 2 Forwards and 1 Center |
| Hybrid positions | Players listed as G-F or F-C are handled with cross-constraints, so each fills exactly one slot and no player is counted twice |
| Budget | `Σ (Salary_i · SEL_i) ≤ Cap` |
| Binary | `SEL_i` is binary |

### 5.3 Objective function

| Scenario | Objective |
|---|---|
| No cap | Maximize `Σ (PIE_i · SEL_i)` |
| With cap ($150M, $105M, $75M) | Maximize `Σ (Value_i · SEL_i)` |

Solver method: Simplex LP

![Solver architecture](img/solver_architecture.png)

## 6. Scenarios and Results

### 6.1 Unconstrained optimum

Maximizing raw PIE with no budget limit selects Giannis Antetokounmpo, Nikola Jokić, Victor Wembanyama, Shai Gilgeous-Alexander and Luka Dončić.

- Cumulative PIE: 1.030
- Total salary: $211.39M, far above any salary cap.

This lineup is the reference (100%) for the capped scenarios.

### 6.2 Capped scenarios

| Scenario | Salary spent | % of optimal cost | PIE retained |
|---|---|---|---|
| No cap | $211.39M | 100.00% | 100.00% (PIE 1.030) |
| $150M | $119.96M | 56.75% | 91.65% |
| $105M | _TODO_ | _TODO_ | _TODO_ |
| $75M | $74.60M | 35.29% | 83.69% (PIE 0.862) |

### 6.3 Structural pattern

Under budget constraints the Solver converges on a recognizable composition:

- Young or low-cost centers (Victor Wembanyama, Jalen Duren, Robert Williams III), whose rookie-scale or cheap contracts generate large positive Value.
- One superstar whose production justifies a near-maximum contract (Shai Gilgeous-Alexander).
- Efficient low-cost guards (T.J. McConnell, Jordan Miller) to fill the remaining slots.

This reflects the economics of NBA contracts: The highest return per dollar comes from players whose salary is structurally below their production, while a single superstar is still worth paying for.

## 7. Assumptions and Limitations

- Objective mismatch: With a cap, the model maximizes cumulative Value, but results are reported as % of PIE retained. Maximizing Value does not guarantee the highest possible PIE under the budget.
- Single season: One season of PIE is noisy; no multi-year smoothing is applied.
- Additive lineup model: PIE is summed across players, ignoring spacing, role overlap and positional synergy.
- Salary is not market price: Rookie-scale and Two-Way contracts are cheap by construction and are favoured by the model.
- One regression for all players: The same line is fitted to every player; no separation by position, age or contract type.
- Box-score metric: PIE does not fully capture defensive impact.
- Availability ignored: Injury risk and minutes load are not modeled.
- Manual data: The 13 manually added players introduce a small risk of entry errors.

## 8. Future Work

- Add multi-season data to reduce PIE noise.
- Add synergy or role-balance terms instead of purely additive PIE.
- Test non-linear or piecewise regressions, or fit by position.
- Compare against alternative metrics (e.g. BPM, EPM).
- Include contract status (rookie scale, Two-Way, veteran minimum) as an explicit variable.
- Run a PIE-maximizing optimization under each cap and compare it with the Value-maximizing one.
