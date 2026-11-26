"""Offline T04 checks; no ROS or physical sensor dependencies."""
from dataclasses import replace

import numpy as np
import pytest

from depth_validation import validate_depth
from synthetic_depth import calibration, make_fixture


@pytest.mark.parametrize('name, count', [
    ('uniform', 48), ('patch', 48), ('missing', 46), ('invalid', 44),
])
def test_valid_counts(name, count):
    result = validate_depth(make_fixture(name), calibration())
    assert result.valid_count == count
    assert result.invalid_count == 48 - count
    assert result.valid.dtype == np.bool_
    assert result.depth_m.dtype == np.float32
    np.testing.assert_array_equal(np.isnan(result.depth_m), ~result.valid)


def test_known_values_preserved():
    fixture = make_fixture('patch')
    result = validate_depth(fixture, calibration())
    expected = np.full((6, 8), 5.0, dtype=np.float32)
    expected[2:4, 3:5] = 2.0
    np.testing.assert_array_equal(result.depth_m, expected)


def test_non_destructive_and_independent():
    fixture = make_fixture('invalid')
    original = fixture.data
    result = validate_depth(fixture, calibration())
    assert fixture.data == original
    assert not np.shares_memory(result.depth_m, fixture.pixels)
    assert not result.depth_m.flags.writeable
    assert not result.valid.flags.writeable


@pytest.mark.parametrize('name', ['uniform', 'patch', 'missing'])
def test_integer_and_float_formats_agree(name):
    a = validate_depth(make_fixture(name, '32FC1'), calibration())
    b = validate_depth(make_fixture(name, '16UC1'), calibration())
    np.testing.assert_array_equal(a.depth_m, b.depth_m)
    np.testing.assert_array_equal(a.valid, b.valid)


def test_entire_image_missing():
    fixture = replace(make_fixture(), pixels=np.full((6, 8), np.nan, dtype='<f4'))
    result = validate_depth(fixture, calibration())
    assert result.valid_count == 0
    assert result.invalid_count == 48
    assert np.isnan(result.depth_m).all()


@pytest.mark.parametrize('changes', [
    {'encoding': 'unknown'}, {'unit': 'mm'}, {'metres_per_unit': 0.001},
    {'frame_id': ''}, {'stamp_ns': -1},
    {'pixels': np.empty((0, 8), dtype='<f4')},
    {'pixels': np.ones((6, 8), dtype=np.float64)},
    {'pixels': np.ones((6, 8), dtype='>f4')},
    {'pixels': np.ones((6, 16), dtype='<f4')[:, ::2]},
    {'pixels': np.ones(48, dtype='<f4')},
])
def test_reject_malformed_fixture(changes):
    with pytest.raises(ValueError):
        validate_depth(replace(make_fixture(), **changes), calibration())


@pytest.mark.parametrize('changes', [
    {'width': 9}, {'height': 5}, {'frame_id': 'other'}, {'stamp_ns': 2},
    {'fx': 0.0}, {'fy': float('nan')}, {'cx': None},
])
def test_reject_inconsistent_metadata(changes):
    info = {**calibration(), **changes}
    with pytest.raises(ValueError):
        validate_depth(make_fixture(), info)


@pytest.mark.parametrize('fixture, info', [(None, calibration()), (make_fixture(), None)])
def test_missing_inputs(fixture, info):
    with pytest.raises(ValueError):
        validate_depth(fixture, info)
