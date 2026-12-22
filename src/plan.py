"""Acetabular geometry estimation: sphere fit + cup-axis orientation
relative to the Anterior Pelvic Plane (APP).

This is a geometric approximation exercise, not a validated clinical
measurement tool. See README for scope, the angle-definition caveat, and
known limitations.
"""
import numpy as np
from scipy import ndimage

from src.landmarks import mask_world_points


def surface_points(data: np.ndarray, label: int) -> np.ndarray:
    """Voxel indices on the boundary of `label` (label voxels with at least
    one non-label 6-connected neighbour)."""
    binary = data == label
    eroded = ndimage.binary_erosion(binary, structure=ndimage.generate_binary_structure(3, 1))
    surface = binary & ~eroded
    return np.argwhere(surface)


def fit_sphere(points: np.ndarray):
    """Linear least-squares sphere fit: minimizes algebraic residual of
    |p-c|^2 = r^2 over all points. Returns (center, radius)."""
    A = np.hstack([2 * points, np.ones((points.shape[0], 1))])
    b = (points ** 2).sum(axis=1)
    sol, *_ = np.linalg.lstsq(A, b, rcond=None)
    center = sol[:3]
    radius = np.sqrt(sol[3] + (center ** 2).sum())
    return center, radius


def acetabular_region(surface_world: np.ndarray, hip_bone_world: np.ndarray,
                       side: str, capture_radius_mm: float = 38.0):
    """Seed near the acetabulum (lateral-most surface point in the mid
    40-75% height band of the hip bone) and take all surface points within
    `capture_radius_mm` of that seed as the local point cloud to fit.

    `side` is 'left' or 'right' -- determines which x-direction counts as
    "lateral" (left hip bone: more negative x is more lateral; right hip
    bone: more positive x is more lateral).
    """
    zmax, zmin = hip_bone_world[:, 2].max(), hip_bone_world[:, 2].min()
    zlo = zmin + 0.40 * (zmax - zmin)
    zhi = zmin + 0.75 * (zmax - zmin)
    band = surface_world[(surface_world[:, 2] >= zlo) & (surface_world[:, 2] <= zhi)]
    if band.shape[0] == 0:
        band = surface_world
    if side == "left":
        seed = band[np.argmin(band[:, 0])]
    else:
        seed = band[np.argmax(band[:, 0])]
    dist = np.linalg.norm(surface_world - seed, axis=1)
    local = surface_world[dist <= capture_radius_mm]
    return local, seed


def cup_axis_from_sphere(local_points: np.ndarray, center: np.ndarray) -> np.ndarray:
    """Direction the acetabular cup opens toward: the bone point cloud
    covers most of the sphere except the open (lateral/anteroinferior)
    cap, so the opening direction points from the point-cloud centroid
    through the sphere center, continuing outward."""
    centroid = local_points.mean(axis=0)
    axis = center - centroid
    norm = np.linalg.norm(axis)
    if norm < 1e-6:
        return np.array([0.0, 0.0, 0.0])
    return axis / norm


def app_angles(cup_axis_world: np.ndarray, x_axis, y_axis, n_axis) -> dict:
    """Project the cup axis into the APP frame and report two angles
    defined directly from that frame (NOT Murray's radiographic
    inclination/anteversion, which are defined on the coronal plane of a
    supine AP pelvis film and require an additional geometric conversion
    -- see README). Here:

    - app_inclination: angle, in the plane spanned by the transverse (x)
      and craniocaudal (y) axes, between the cup axis and the transverse
      axis. 0 degrees = pointing purely laterally (horizontal); grows
      positive as the axis tilts inferior (the native acetabulum opens
      laterally *and* inferiorly, so a positive value is expected).
    - app_anteversion: angle of the cup axis out of the coronal (x-y)
      plane, toward anterior (+n). 0 degrees = no anterior tilt.

    Sign convention check (see README for the full honest account): this
    formula is the one consistent with the stated design intent above
    ("positive = tilts inferior"), since `y_axis` points superior, so an
    axis tilted toward inferior has `dy_superior < 0`, and negating it
    before `arctan2` makes that case positive. On the real 117-case
    batch this formula nonetheless came out *negative* on average for
    essentially every subset/side group. We considered dropping the
    negation to make the sign match the literature's positive
    convention, but rejected that: on the exact same synthetic-geometry
    reasoning used to derive this formula, dropping the negation would
    mean "positive = tilts *superior*", contradicting both the design
    intent and anatomy (the native acetabulum opens inferiorly, not
    superiorly). A sign that only matches literature after an
    unprincipled flip is not evidence the method is correct; it is
    evidence that `cup_axis_from_sphere`'s estimated opening direction
    does not reliably point inferior on real bone surfaces, even though
    it is validated as correct on clean synthetic spheres (see
    `tests/test_plan.py`). The negation is kept here because it is the
    only choice consistent with the stated definitions; the resulting
    negative, high-variance real-data inclination is reported as-is in
    the README as a limitation, not patched away by flipping a sign.
    """
    dx = float(np.dot(cup_axis_world, x_axis))
    dy_superior = float(np.dot(cup_axis_world, y_axis))
    dn_anterior = float(np.dot(cup_axis_world, n_axis))
    inclination = np.degrees(np.arctan2(-dy_superior, abs(dx)))
    anteversion = np.degrees(np.arcsin(np.clip(dn_anterior, -1.0, 1.0)))
    return {"app_inclination_deg": inclination, "app_anteversion_deg": anteversion}
