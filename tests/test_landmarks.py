import numpy as np

from src.landmarks import anterior_pelvic_plane


def test_app_frame_orientation_on_canonical_points():
    """With ASIS_L/ASIS_R/pubic placed at textbook-like positions (ASIS
    pair level and anterior, pubic lower and roughly midline), the
    resulting frame must have x pointing right, n pointing anterior, and
    y pointing superior -- this is the exact bug this project hit once
    (see README and the comment in anterior_pelvic_plane): a wrong
    cross-product order produced a frame whose anterior axis was
    silently flipped to posterior.
    """
    asis_l = np.array([-120.0, 30.0, 100.0])
    asis_r = np.array([120.0, 30.0, 100.0])
    pubic_mid = np.array([0.0, 40.0, -60.0])

    origin, x_axis, y_axis, n_axis = anterior_pelvic_plane(asis_l, asis_r, pubic_mid)

    assert x_axis[0] > 0.9        # points right
    assert n_axis[1] > 0.9        # points anterior
    assert y_axis[2] > 0.9        # points superior

    # right-handed: x cross n should equal y
    assert np.allclose(np.cross(x_axis, n_axis), y_axis, atol=1e-6)
