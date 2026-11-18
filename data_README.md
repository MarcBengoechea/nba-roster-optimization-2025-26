# Data Dictionary

Place this file at `data/README.md`.

## Folder layout

| Path | Description |
|---|---|
| `raw/nba_api_stats_2025.csv` | Unmodified player statistics from the official NBA API (582 players). |
| `raw/nba_salaries_2025.csv` | Unmodified 2025-26 salary data. |
| `processed/nba_players_2025_26.xlsx` | Cleaned and merged dataset, VOE model and Solver scenarios. |

Raw files are never edited; all transformations live in the processed workbook.

## Processed workbook: key fields

_Adjust column names to match the actual workbook._

| Field | Description |
|---|---|
| `PLAYER` | Player name (trimmed, `CHAR(160)` removed). |
| `POS` | Position group: G, F, C or hybrid (G-F, F-C). |
| `GP` | Games played. |
| `MIN` | Minutes per game. |
| `TOTAL_MIN` | Total minutes played (`GP × MIN`). |
| `PIE` | Player Impact Estimate. |
| `SALARY` | 2025-26 salary in USD. |
| `COST_PER_MIN` | `SALARY / TOTAL_MIN`. |
| `LN_COST_PER_MIN` | Natural log of cost per minute. |
| `PIE_EXPECTED` | Output of `FORECAST.LINEAR` on `LN_COST_PER_MIN`. |
| `VALUE` | `PIE − PIE_EXPECTED`. Positive = bargain, negative = overpaid. |
| `SEL_*` | Binary Solver decision variable, one column per scenario. |

## Filters applied

- Rotation players only: `GP ≥ 25` and `MIN ≥ 10` → 340 of 582 players.
- 13 players added manually (late signings / Two-Way contracts).

## Known caveats

- Hybrid positions are handled through cross-constraints in Solver, not by assigning each player a single position.
- Salary figures reflect contract data at the time of retrieval (_add date_).
