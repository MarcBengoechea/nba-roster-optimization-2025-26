# Methodology

Place this file at `docs/methodology.md`.

## 1. Problem statement

Build the best starting five (2 G, 2 F, 1 C) for the 2025-26 NBA season under several salary budgets, by measuring each player's production relative to what their salary would predict.

## 2. Sample construction

1. Stats for 582 players were pulled from the official NBA API.
2. Merged with salaries using `XLOOKUP` + `TRIM` + `SUBSTITUTE(…, CHAR(160), " ")`.
3. 13 missing players were added manually.
4. Rotation filter (`GP ≥ 25`, `MIN ≥ 10`) → **340 players**.

## 3. Choice of metric

| Metric | Verdict | Reason |
|---|---|---|
| Plus/Minus | Rejected | Strongly depends on teammates and team quality. |
| PIE | Chosen | Official, box-score based, measures individual share of game events. |

## 4. Value Over Expected

```
cost_per_min   = salary / total_minutes
x              = LN(cost_per_min)
PIE_expected   = FORECAST.LINEAR(x, PIE_range, x_range)
Value          = PIE_actual − PIE_expected
```

**Why a log transform?** Returns to salary are diminishing. A linear model on raw salary would over-reward cheap players; the log compresses the scale so the fit is meaningful across the whole range.

**Why a residual instead of a ratio?** A ratio (`PIE / salary`) explodes for minimum contracts. A residual compares each player against the expected level for their pay band.

## 5. Optimization model

**Variables:** `SEL_i ∈ {0,1}` for each of the 340 players.

**Constraints**

- `Σ SEL_i = 5`
- Guards = 2, Forwards = 2, Centers = 1, with cross-constraints so hybrid players (G-F, F-C) fill exactly one slot.
- `Σ salary_i · SEL_i ≤ Cap`

**Objectives**

- No cap: maximize `Σ PIE_i · SEL_i`.
- With cap ($150M, $105M, $75M): maximize `Σ Value_i · SEL_i`.

**Solver method:** Simplex LP / Evolutionary (_state which one was used_).

## 6. Results summary

| Scenario | Salary | % of optimal cost | PIE retained |
|---|---|---|---|
| No cap | $211.39M | 100.00% | 100.00% |
| $150M | $119.96M | 56.75% | 91.65% |
| $105M | _TODO_ | _TODO_ | _TODO_ |
| $75M | $74.60M | 35.29% | 83.69% |

## 7. Limitations and future work

- Add multi-season data to reduce PIE noise.
- Add synergy or role-balance terms instead of purely additive PIE.
- Test non-linear or piecewise regressions.
- Compare against alternative metrics (e.g. EPM, RAPTOR-style, BPM).
- Account for contract status (rookie scale, Two-Way) as an explicit variable.
