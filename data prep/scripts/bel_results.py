"""Join official Belmont stake finishes from Brisnet ``.RES`` files onto DRF frames."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from brisnet_results import load_results_directory, load_results_file, results_path_for_drf
from derby_reference import normalize_horse_name_key

# Brisnet ``todays_race_classification`` substrings (DRF) ↔ ``race_name`` tokens (RES).
_BELMONT_CLASS = "Belmont"
_WOODY_STEPHENS_CLASS = "WStphn"
_EASY_GOER_CLASS = "EasyGoer"

_BELMONT_RES = "Belmont-G1"
_WOODY_STEPHENS_RES = "WStphn"
_EASY_GOER_RES = "EasyGoer"


def _race_year_series(dates: pd.Series) -> pd.Series:
    return pd.to_datetime(dates, errors="coerce").dt.year


def _filter_res_races(res: pd.DataFrame, race_name_token: str) -> pd.DataFrame:
    if res.empty:
        return res
    mask = res["race_name"].astype(str).str.contains(race_name_token, na=False)
    return res.loc[mask].copy()


def _belmont_results_table(res: pd.DataFrame) -> pd.DataFrame:
    ref = _filter_res_races(res, _BELMONT_RES)
    if ref.empty:
        return ref
    ref = ref.rename(columns={"horse_name": "ref_horse_name"})
    ref["race_year"] = ref["card_date"].dt.year
    return ref[
        [
            "race_year",
            "horse_name_key",
            "ref_horse_name",
            "official_finish_position",
            "official_final_odds",
        ]
    ].drop_duplicates(subset=["race_year", "horse_name_key"])


def _woody_stephens_results_table(res: pd.DataFrame) -> pd.DataFrame:
    ref = _filter_res_races(res, _WOODY_STEPHENS_RES)
    if ref.empty:
        return ref
    ref = ref.rename(columns={"horse_name": "ref_horse_name"})
    ref["race_year"] = ref["card_date"].dt.year
    return ref[
        [
            "race_year",
            "horse_name_key",
            "ref_horse_name",
            "official_finish_position",
            "official_final_odds",
        ]
    ].drop_duplicates(subset=["race_year", "horse_name_key"])


def _easy_goer_results_table(res: pd.DataFrame) -> pd.DataFrame:
    ref = _filter_res_races(res, _EASY_GOER_RES)
    if ref.empty:
        return ref
    ref = ref.rename(columns={"horse_name": "ref_horse_name"})
    ref["race_year"] = ref["card_date"].dt.year
    return ref[
        [
            "race_year",
            "horse_name_key",
            "ref_horse_name",
            "official_finish_position",
            "official_final_odds",
        ]
    ].drop_duplicates(subset=["race_year", "horse_name_key"])


def merge_official_bel_results(
    df: pd.DataFrame,
    results: Path | pd.DataFrame,
    *,
    copy: bool = True,
    warn_name_mismatches: bool = True,
    warn_unmatched_woody: bool = False,
    warn_unmatched_easy_goer: bool = False,
) -> pd.DataFrame:
    """Attach ``official_finish_position`` / ``official_final_odds`` for Belmont-week stakes.

    Uses Brisnet ``.RES`` rows keyed by stake:
    - **Belmont Stakes** (``Belmont``)
    - **Woody Stephens** (``WStphn``)
    - **Easy Goer** (``EasyGoer``)
    """
    if isinstance(results, (str, Path)):
        res = load_results_directory(Path(results))
    else:
        res = results

    out = df.copy() if copy else df
    for col in ("date", "horse_name", "post_position", "track", "todays_race_classification", "race"):
        if col not in out.columns:
            raise KeyError(f"DataFrame must include {col!r}")

    if "official_finish_position" not in out.columns:
        out["official_finish_position"] = pd.NA
    if "official_final_odds" not in out.columns:
        out["official_final_odds"] = pd.NA

    if res.empty:
        print("Warning: no .RES results loaded; skipping official merge.", file=sys.stderr)
        return out

    bel_ref = _belmont_results_table(res)
    ws_ref = _woody_stephens_results_table(res)
    eg_ref = _easy_goer_results_table(res)

    # --- Belmont Stakes ---
    bel_mask = out["todays_race_classification"].astype(str).str.contains(_BELMONT_CLASS, na=False)
    if bel_mask.any() and not bel_ref.empty:
        sub = out.loc[bel_mask].copy()
        sub = sub.drop(columns=["official_finish_position", "official_final_odds"], errors="ignore")
        sub["race_year"] = _race_year_series(sub["date"])
        sub["horse_name_key"] = sub["horse_name"].map(normalize_horse_name_key)
        joined = sub.merge(bel_ref, on=["race_year", "horse_name_key"], how="left")
        if len(joined) != len(sub):
            raise RuntimeError("Belmont Stakes merge row count mismatch")
        if warn_name_mismatches:
            missing = joined[joined["official_finish_position"].isna()]
            for _idx, row in missing.iterrows():
                print(
                    f"Warning: Belmont Stakes row without .RES finish year={row.get('race_year')} "
                    f"horse={row.get('horse_name')!r}",
                    file=sys.stderr,
                )
        out.loc[bel_mask, "official_finish_position"] = joined["official_finish_position"].values
        out.loc[bel_mask, "official_final_odds"] = joined["official_final_odds"].values

    # --- Woody Stephens ---
    ws_mask = out["todays_race_classification"].astype(str).str.contains(_WOODY_STEPHENS_CLASS, na=False)
    if ws_mask.any() and not ws_ref.empty:
        sub = out.loc[ws_mask].copy()
        sub = sub.drop(columns=["official_finish_position", "official_final_odds"], errors="ignore")
        sub["race_year"] = _race_year_series(sub["date"])
        sub["horse_name_key"] = sub["horse_name"].map(normalize_horse_name_key)
        joined = sub.merge(ws_ref, on=["race_year", "horse_name_key"], how="left")
        if len(joined) != len(sub):
            raise RuntimeError("Woody Stephens merge row count mismatch")
        if warn_unmatched_woody:
            for _idx, row in joined[joined["official_finish_position"].isna()].iterrows():
                print(
                    f"Warning: Woody Stephens row without official finish year={row.get('race_year')} "
                    f"horse={row.get('horse_name')!r}",
                    file=sys.stderr,
                )
        out.loc[ws_mask, "official_finish_position"] = joined["official_finish_position"].values
        out.loc[ws_mask, "official_final_odds"] = joined["official_final_odds"].values

    # --- Easy Goer ---
    eg_mask = out["todays_race_classification"].astype(str).str.contains(_EASY_GOER_CLASS, na=False)
    if eg_mask.any() and not eg_ref.empty:
        sub = out.loc[eg_mask].copy()
        sub = sub.drop(columns=["official_finish_position", "official_final_odds"], errors="ignore")
        sub["race_year"] = _race_year_series(sub["date"])
        sub["horse_name_key"] = sub["horse_name"].map(normalize_horse_name_key)
        joined = sub.merge(eg_ref, on=["race_year", "horse_name_key"], how="left")
        if len(joined) != len(sub):
            raise RuntimeError("Easy Goer merge row count mismatch")
        if warn_unmatched_easy_goer:
            for _idx, row in joined[joined["official_finish_position"].isna()].iterrows():
                print(
                    f"Warning: Easy Goer row without official finish year={row.get('race_year')} "
                    f"horse={row.get('horse_name')!r}",
                    file=sys.stderr,
                )
        out.loc[eg_mask, "official_finish_position"] = joined["official_finish_position"].values
        out.loc[eg_mask, "official_final_odds"] = joined["official_final_odds"].values

    return out


def merge_official_bel_results_for_drf(
    df: pd.DataFrame,
    drf_path: str | Path,
    results_dir: str | Path,
    **kwargs: object,
) -> pd.DataFrame:
    """Merge using the ``.RES`` file that pairs with a single ``.DRF`` (same basename)."""
    res_path = results_path_for_drf(drf_path, results_dir)
    if res_path is None:
        return merge_official_bel_results(df, load_results_directory(results_dir), **kwargs)
    return merge_official_bel_results(df, load_results_file(res_path), **kwargs)
