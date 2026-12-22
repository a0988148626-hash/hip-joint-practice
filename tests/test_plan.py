"""Unit tests for src/plan.py on synthetic point clouds (no real CT data
needed). Verifies the sphere fit and cup-axis direction on a known
geometry: a sphere with one spherical cap removed, where the removed
cap's center direction is known in advance.
"""
import numpy as np
import pytest

from src.plan import fit_sphere, cup_axis_from_sphere, app_angles


def sphere_with_cap_removed(center, radius, open_direction, cap_half_angle_deg, n=4000, seed=0):
    """Generate points on a sphere, excluding a cap of half-angle
    `cap_half_angle_deg` around `open_direction` (the "missing" opening)."""
    rng = np.random.default_rng(seed)
    open_direction = open_direction / np.linalg.norm(open_direction)
    pts = rng.normal(size=(n, 3))
    pts /= np.linalg.norm(pts, axis=1, keepdims=True)
    cos_thresh = np.cos(np.radians(cap_half_angle_deg))
    keep = (pts @ open_direction) < cos_thresh  # exclude the cap around open_direction
    pts = pts[keep]
    return pts * radius + center


def test_fit_sphere_recovers_center_and_radius():
    center = np.array([12.0, -30.0, 5.0])
    radius = 25.0
    pts = sphere_with_cap_removed(center, radius, open_direction=np.array([1.0, 0.0, 0.0]),
                                   cap_half_angle_deg=35)
    est_center, est_radius = fit_sphere(pts)
    assert np.linalg.norm(est_center - center) < 1.5
    assert abs(est_radius - radius) < 1.5


@pytest.mark.parametrize("open_dir", [
    np.array([1.0, 0.0, 0.0]),
    np.array([0.0, 1.0, 0.0]),
    np.array([-1.0, -1.0, 0.5]),
])
def test_cup_axis_matches_known_opening_direction(open_dir):
    center = np.array([0.0, 0.0, 0.0])
    radius = 20.0
    open_dir = open_dir / np.linalg.norm(open_dir)
    pts = sphere_with_cap_removed(center, radius, open_dir, cap_half_angle_deg=35)
    est_center, _ = fit_sphere(pts)
    axis = cup_axis_from_sphere(pts, est_center)
    cos_angle = np.dot(axis, open_dir)
    assert cos_angle > 0.95  # within ~18 degrees of the true opening direction


def test_app_angles_sign_convention():
    """Locks in the sign convention chosen empirically in app_angles
    (see its docstring): a cup axis tilted toward inferior should give a
    *positive* inclination, and one tilted toward anterior should give a
    *positive* anteversion."""
    x_axis = np.array([1.0, 0.0, 0.0])
    y_axis = np.array([0.0, 0.0, 1.0])  # superior
    n_axis = np.array([0.0, 1.0, 0.0])  # anterior

    inferior_tilted_axis = np.array([1.0, 0.0, -0.5])
    inferior_tilted_axis /= np.linalg.norm(inferior_tilted_axis)
    angles = app_angles(inferior_tilted_axis, x_axis, y_axis, n_axis)
    assert angles["app_inclination_deg"] > 0

    anterior_tilted_axis = np.array([1.0, 0.5, 0.0])
    anterior_tilted_axis /= np.linalg.norm(anterior_tilted_axis)
    angles = app_angles(anterior_tilted_axis, x_axis, y_axis, n_axis)
    assert angles["app_anteversion_deg"] > 0
