import time
import pandas as pd
from nba_api.stats.endpoints import leaguedashplayerstats


def fetch_nba_player_stats(season: str = "2025-26") -> pd.DataFrame:
    """Fetch per-game basic and advanced regular season stats from stats.nba.com."""
    print(f"Fetching basic stats ({season})...")
    df_base = leaguedashplayerstats.LeagueDashPlayerStats(
        season=season,
        season_type_all_star="Regular Season",
        per_mode_detailed="PerGame",
        measure_type_detailed_defense="Base",
        timeout=60,
    ).get_data_frames()[0]

    # Brief pause to prevent rate-limiting from the official API
    time.sleep(1.5)

    print(f"Fetching advanced stats ({season})...")
    df_adv = leaguedashplayerstats.LeagueDashPlayerStats(
        season=season,
        season_type_all_star="Regular Season",
        per_mode_detailed="PerGame",
        measure_type_detailed_defense="Advanced",
        timeout=60,
    ).get_data_frames()[0]

    base_cols = [
        "PLAYER_ID", "PLAYER_NAME", "TEAM_ABBREVIATION", "AGE", "GP", "MIN",
        "PTS", "REB", "AST", "STL", "BLK", "TOV", "FG_PCT", "FG3_PCT", "FT_PCT", "PLUS_MINUS"
    ]
    adv_cols = [
        "PLAYER_ID", "OFF_RATING", "DEF_RATING", "NET_RATING",
        "TS_PCT", "USG_PCT", "AST_PCT", "REB_PCT", "PIE"
    ]

    return pd.merge(df_base[base_cols], df_adv[adv_cols], on="PLAYER_ID", how="inner")


def export_to_excel(df: pd.DataFrame, output_file: str = "nba_players_2025_26.xlsx") -> None:
    """Export the merged DataFrame to a formatted Excel spreadsheet."""
    with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Regular_Season_25_26", index=False)
        ws = writer.sheets["Regular_Season_25_26"]
        ws.freeze_panes = "A2"

        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = min(max_len + 3, 35)

    print(f"Excel file successfully generated: {output_file} ({len(df)} players)")


if __name__ == "__main__":
    df_players = fetch_nba_player_stats("2025-26")
    export_to_excel(df_players, "nba_players_2025_26.xlsx")
