#!/usr/bin/env python3
"""Batch-run acetabular cup-axis geometry estimation over the downloaded
CTPelvic1K CLINIC / CLINIC-metal masks and write one row per hip side to a
CSV. See README for method, scope, and known limitations -- this is a
geometric plausibility exercise, not a validated measurement tool.
"""
import argparse
import csv
from pathlib import Path

import nibabel as nib
import numpy as np

from src.landmarks import (
    LABEL_LEFT_HIP, LABEL_RIGHT_HIP,
    mask_world_points, find_asis, find_pubic_tubercle, anterior_pelvic_plane,
)
from src.plan import surface_points, fit_sphere, acetabular_region, cup_axis_from_sphere, app_angles


def find_case_masks(data_dir: Path):
    """Yield (subset, case_id, mask_path) for every mask file under data_dir."""
    for subset_dir in sorted(data_dir.iterdir()):
        if not subset_dir.is_dir():
            continue
        masks_dir = subset_dir / "masks"
        if not masks_dir.exists():
            continue
        for mask_path in sorted(masks_dir.glob("*.nii.gz")):
            case_id = mask_path.stem.replace(".nii", "")
            yield subset_dir.name, case_id, mask_path


def process_case(mask_path: Path):
    img = nib.load(str(mask_path))
    data = img.get_fdata()
    affine = img.affine

    left_pts = mask_world_points(data, affine, LABEL_LEFT_HIP)
    right_pts = mask_world_points(data, affine, LABEL_RIGHT_HIP)
    if left_pts.shape[0] < 1000 or right_pts.shape[0] < 1000:
        raise ValueError(f"missing or tiny hip bone label(s): "
                          f"left={left_pts.shape[0]} right={right_pts.shape[0]} voxels")

    asis_l = find_asis(left_pts)
    asis_r = find_asis(right_pts)
    midline_x = (asis_l[0] + asis_r[0]) / 2.0
    pub_l = find_pubic_tubercle(left_pts, midline_x)
    pub_r = find_pubic_tubercle(right_pts, midline_x)
    pub_mid = (pub_l + pub_r) / 2.0
    origin, x_axis, y_axis, n_axis = anterior_pelvic_plane(asis_l, asis_r, pub_mid)
    asis_separation_mm = float(np.linalg.norm(asis_r - asis_l))

    results = {}
    for side, label, hip_pts in [("left", LABEL_LEFT_HIP, left_pts), ("right", LABEL_RIGHT_HIP, right_pts)]:
        surf_idx = surface_points(data, label)
        ones = np.ones((surf_idx.shape[0], 1))
        surf_world = (affine @ np.hstack([surf_idx, ones]).T).T[:, :3]
        local, seed = acetabular_region(surf_world, hip_pts, side)
        center, radius = fit_sphere(local)
        axis = cup_axis_from_sphere(local, center)
        angles = app_angles(axis, x_axis, y_axis, n_axis)
        results[side] = {
            "cup_radius_mm": radius,
            "n_local_surface_points": local.shape[0],
            **angles,
        }
    return asis_separation_mm, results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="data/raw")
    ap.add_argument("--out", default="outputs/batch")
    args = ap.parse_args()

    data_dir = Path(args.data_dir)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    errors = []
    for subset, case_id, mask_path in find_case_masks(data_dir):
        try:
            asis_sep, results = process_case(mask_path)
        except Exception as e:
            errors.append({"subset": subset, "case_id": case_id, "error": str(e)})
            print(f"FAILED {subset}/{case_id}: {e}")
            continue
        for side in ("left", "right"):
            r = results[side]
            rows.append({
                "subset": subset,
                "case_id": case_id,
                "side": side,
                "asis_separation_mm": round(asis_sep, 2),
                "cup_radius_mm": round(r["cup_radius_mm"], 2),
                "n_local_surface_points": r["n_local_surface_points"],
                "app_inclination_deg": round(r["app_inclination_deg"], 2),
                "app_anteversion_deg": round(r["app_anteversion_deg"], 2),
            })
        print(f"OK {subset}/{case_id}")

    csv_path = out_dir / "batch_results.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    if errors:
        import json
        with open(out_dir / "batch_errors.json", "w") as f:
            json.dump(errors, f, indent=2)

    print(f"\n{len(rows)//2} cases OK, {len(errors)} failed. Wrote {csv_path}")


if __name__ == "__main__":
    main()
