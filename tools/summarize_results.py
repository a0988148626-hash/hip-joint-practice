#!/usr/bin/env python3
"""Summarize batch_run.py's output CSV: per-subset/side descriptive
stats, plus a plausibility check against literature-cited native
acetabular inclination/anteversion ranges. See README for the sources
of the cited ranges and the honest interpretation of these numbers.
"""
import argparse
import pandas as pd

# Cited ranges (see README "Results" section for sources):
#   inclination (abduction): 31-46 deg (90% range, conventional CT study)
#   anteversion: 14-31 deg (90% range, conventional CT study)
LIT_INCLINATION_RANGE = (31, 46)
LIT_ANTEVERSION_RANGE = (14, 31)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="outputs/batch/batch_results.csv")
    args = ap.parse_args()

    df = pd.read_csv(args.csv)

    print(f"n = {len(df)} hip sides ({df.case_id.nunique()} cases)\n")
    for (subset, side), g in df.groupby(["subset", "side"]):
        print(f"--- {subset} / {side} (n={len(g)}) ---")
        print(g[["cup_radius_mm", "app_inclination_deg", "app_anteversion_deg"]]
              .describe().round(1).to_string())
        print()

    incl_in_range = df.app_inclination_deg.between(*LIT_INCLINATION_RANGE).mean() * 100
    ante_in_range = df.app_anteversion_deg.between(*LIT_ANTEVERSION_RANGE).mean() * 100
    incl_wrong_sign = (df.app_inclination_deg < 0).mean() * 100
    ante_wrong_sign = (df.app_anteversion_deg < 0).mean() * 100

    print("=== Plausibility check against literature-cited native ranges ===")
    print(f"inclination in {LIT_INCLINATION_RANGE} deg: {incl_in_range:.1f}%  "
          f"(wrong sign / negative: {incl_wrong_sign:.1f}%)")
    print(f"anteversion in {LIT_ANTEVERSION_RANGE} deg: {ante_in_range:.1f}%  "
          f"(wrong sign / negative: {ante_wrong_sign:.1f}%)")


if __name__ == "__main__":
    main()
