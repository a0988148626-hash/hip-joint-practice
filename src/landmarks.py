"""Pelvic landmark estimation from a CTPelvic1K-style segmentation mask.

Labels follow the CTPelvic1K 4-label convention: 1=sacrum, 2=left hip bone,
3=right hip bone, 4=lumbar vertebrae. World coordinates are assumed to be
RAS+ (nibabel's convention when using the image affine): +x = right,
+y = anterior, +z = superior.

These are coarse geometric approximations of ASIS and pubic tubercle, not
a trained landmark detector. See README for validation and known failure
modes.
"""
import numpy as np

LABEL_LEFT_HIP = 2
LABEL_RIGHT_HIP = 3


def mask_world_points(data: np.ndarray, affine: np.ndarray, label: int) -> np.ndarray:
    """Voxel indices for `label`, converted to world mm coordinates."""
    idx = np.argwhere(data == label)
    if idx.size == 0:
        return idx.reshape(0, 3)
    ones = np.ones((idx.shape[0], 1))
    homo = np.hstack([idx, ones])
    world = (affine @ homo.T).T[:, :3]
    return world


def find_asis(hip_bone_points: np.ndarray, z_band_frac: float = 0.25) -> np.ndarray:
    """Approximate the anterior superior iliac spine.

    Heuristic: within the top `z_band_frac` of the hip bone's superior-inferior
    extent (the iliac wing), take the most anterior (max y) point. This is a
    coarse proxy, not a true anatomical landmark detector -- it can be
    misled if the CT field of view crops the iliac crest.
    """
    zmax, zmin = hip_bone_points[:, 2].max(), hip_bone_points[:, 2].min()
    thresh = zmax - z_band_frac * (zmax - zmin)
    band = hip_bone_points[hip_bone_points[:, 2] >= thresh]
    return band[np.argmax(band[:, 1])]


def find_pubic_tubercle(hip_bone_points: np.ndarray, midline_x: float,
                         z_band_frac: float = 0.22,
                         max_dist_from_midline_mm: float = 28.0) -> np.ndarray:
    """Approximate the pubic tubercle.

    Heuristic: within the bottom `z_band_frac` of the hip bone's extent,
    restrict to points within `max_dist_from_midline_mm` of the pelvis's
    own midline (the per-bone x-percentile cutoff used in earlier testing
    was not robust -- it let the two sides pick different, non-symmetric
    structures; an absolute distance from the ASIS-derived midline is
    more stable), then take the most anterior (max y) point in that
    subset. Falls back to the whole inferior band if too few points
    qualify (e.g. the CT field of view starts mid-pelvis).
    """
    zmax, zmin = hip_bone_points[:, 2].max(), hip_bone_points[:, 2].min()
    thresh = zmin + z_band_frac * (zmax - zmin)
    band = hip_bone_points[hip_bone_points[:, 2] <= thresh]
    if band.shape[0] == 0:
        return hip_bone_points[np.argmax(hip_bone_points[:, 1])]
    near_mid = band[np.abs(band[:, 0] - midline_x) <= max_dist_from_midline_mm]
    if near_mid.shape[0] < 20:
        near_mid = band
    return near_mid[np.argmax(near_mid[:, 1])]


def anterior_pelvic_plane(asis_l, asis_r, pubic_mid):
    """Build the Anterior Pelvic Plane (APP) coordinate frame.

    Returns (origin, x_axis, y_axis, n_axis):
      x_axis -- transverse axis, pointing right (ASIS_R - ASIS_L direction)
      n_axis -- plane normal, oriented to point anteriorly
      y_axis -- in-plane axis, pointing superior (completes a right-handed frame)
    Frame is right-handed: y_axis = x_axis cross n_axis (NOT n_axis cross
    x_axis -- that ordering silently flips y_axis to point inferior, and an
    earlier version of this function "fixed" that by negating y_axis and then
    re-deriving n_axis from the negated y_axis, which flips n_axis back to
    posterior without changing its sign-check result. That bug produced
    systematically wrong-signed, high-variance inclination/anteversion
    across the whole batch -- see README).
    """
    origin = (asis_l + asis_r + pubic_mid) / 3.0
    x_axis = asis_r - asis_l
    x_axis = x_axis / np.linalg.norm(x_axis)

    in_plane = pubic_mid - (asis_l + asis_r) / 2.0
    n_axis = np.cross(x_axis, in_plane)
    n_axis = n_axis / np.linalg.norm(n_axis)
    if n_axis[1] < 0:  # ensure it points anteriorly (+y-ish)
        n_axis = -n_axis

    y_axis = np.cross(x_axis, n_axis)
    y_axis = y_axis / np.linalg.norm(y_axis)
    if y_axis[2] < 0:  # defensive: should not trigger given the checks above,
        # but if it does, flip y_axis only -- never re-derive n_axis or x_axis
        # from it, which is exactly the bug described above.
        y_axis = -y_axis

    return origin, x_axis, y_axis, n_axis
