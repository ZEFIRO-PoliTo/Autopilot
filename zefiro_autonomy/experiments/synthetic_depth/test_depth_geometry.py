"""Analytical references for the ideal synthetic camera model."""
from dataclasses import replace

import numpy as np
import pytest

from depth_geometry import reconstruct_fixture
from synthetic_depth import calibration, make_fixture


@pytest.mark.parametrize('name,count', [('uniform', 48), ('patch', 48),
                                       ('missing', 46), ('invalid', 44)])
def test_shape_and_validity(name, count):
    result = reconstruct_fixture(make_fixture(name), calibration())
    assert result.xyz_m.shape == (6, 8, 3)
    assert result.valid.sum() == count
    assert np.isnan(result.xyz_m[~result.valid]).all()
    assert np.isfinite(result.xyz_m[result.valid]).all()


def test_uniform_corners():
    xyz = reconstruct_fixture(make_fixture(), calibration()).xyz_m
    np.testing.assert_allclose(xyz[0, 0], [-2.1875, -1.5625, 5.0])
    np.testing.assert_allclose(xyz[5, 7], [2.1875, 1.5625, 5.0])


def test_patch_analytical_points():
    xyz = reconstruct_fixture(make_fixture('patch'), calibration()).xyz_m
    np.testing.assert_allclose(xyz[2, 3], [-0.125, -0.125, 2.0])
    np.testing.assert_allclose(xyz[3, 4], [0.125, 0.125, 2.0])
    np.testing.assert_allclose(xyz[2, 2], [-0.9375, -0.3125, 5.0])


@pytest.mark.parametrize('name', ['uniform', 'patch', 'missing'])
def test_encodings_agree(name):
    a = reconstruct_fixture(make_fixture(name), calibration())
    b = reconstruct_fixture(make_fixture(name, '16UC1'), calibration())
    np.testing.assert_array_equal(a.valid, b.valid)
    np.testing.assert_allclose(a.xyz_m, b.xyz_m, equal_nan=True)


def test_preserves_metadata_and_source():
    fixture = make_fixture('patch')
    before = fixture.pixels.copy()
    result = reconstruct_fixture(fixture, calibration())
    assert result.frame_id == fixture.frame_id
    assert result.stamp_ns == fixture.stamp_ns
    np.testing.assert_array_equal(fixture.pixels, before)
    assert not result.xyz_m.flags.writeable
    assert not result.valid.flags.writeable


@pytest.mark.parametrize('key,value', [('fx', 9.0), ('cx', 4.0),
                                       ('distortion', (0.1, 0, 0, 0, 0)),
                                       ('distortion', None)])
def test_unsupported_calibration(key, value):
    info = calibration()
    info[key] = value
    with pytest.raises(ValueError):
        reconstruct_fixture(make_fixture(), info)


def test_mismatched_timestamp():
    with pytest.raises(ValueError):
        reconstruct_fixture(replace(make_fixture(), stamp_ns=2), calibration())


def test_forward_projection_roundtrip():
    result = reconstruct_fixture(make_fixture('patch'), calibration())
    x, y, z = np.moveaxis(result.xyz_m, -1, 0)
    v, u = np.indices(z.shape)
    np.testing.assert_allclose(8*x/z + 3.5, u, atol=1e-12)
    np.testing.assert_allclose(8*y/z + 2.5, v, atol=1e-12)
