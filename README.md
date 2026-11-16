# NBA Optimal Lineup Builder 2025-26: A Value Over Expected (VOE) Model
A data analytics project that evaluates NBA player performance versus salary for the 2025-26 season. This repository builds a custom Value Over Expected (VOE) model and uses linear programming (Excel Solver) to construct the most efficient 5-man starting lineups (2 Guards, 2 Forwards, 1 Center) under varying Salary Cap constraints.

# Project Overview:
The NBA imposes strict salary limits, forcing front offices to identify market inefficiencies. Simply dividing a player's performance by their salary (PIE / Salary) heavily skews in favor of minimum-contract players. To solve this, this project calculates a player's Value Over Expected (VOE) by plotting their Cost per Minute on a logarithmic scale against their Player Impact Estimate (PIE).

The model outputs a residual for each player, accurately identifying the league's most undervalued assets (positive residual) and most overpaid contracts (negative residual), which are then fed into optimization algorithms to build the best possible rosters.

# Data Pipeline & Cleaning:
Data was sourced from the official NBA API and cross-referenced with 2025-26 salary datasets from HoopsHype (https://hoopshype.com). 
