"""Independent expected results for deterministic offline image fixtures."""
import numpy as np
import pytest

from synthetic_depth import calibration, make_fixture


def test_uniform():
    np.testing.assert_array_equal(make_fixture().pixels, np.full((6, 8), 5.0))


def test_patch():
    expected = np.full((6, 8), 5.0)
    expected[2:4, 3:5] = 2.0
    np.testing.assert_array_equal(make_fixture('patch').pixels, expected)


def test_missing():
    expected = np.full((6, 8), 5.0)
    expected[0, 0] = expected[5, 7] = np.nan
    np.testing.assert_array_equal(make_fixture('missing').pixels, expected)


def test_invalid_float_values_remain_visible():
    expected = np.full((6, 8), 5.0)
    expected[0, :4] = [0.0, -1.0, np.inf, -np.inf]
    np.testing.assert_array_equal(make_fixture('invalid').pixels, expected)


@pytest.mark.parametrize('encoding,dtype,step,unit,scale', [
    ('32FC1', '<f4', 32, 'm', 1.0),
    ('16UC1', '<u2', 16, 'mm', 0.001),
])
def test_metadata_and_binary_roundtrip(encoding, dtype, step, unit, scale):
    f = make_fixture('patch', encoding)
    assert (f.width, f.height, f.encoding) == (8, 6, encoding)
    assert (f.step, f.is_bigendian, f.unit, f.metres_per_unit) == (step, 0, unit, scale)
    assert len(f.data) == 6 * step
    decoded = np.frombuffer(f.data, dtype=dtype).reshape(6, 8)
    np.testing.assert_array_equal(decoded, f.pixels)
    expected = np.full((6, 8), 5.0 / scale)
    expected[2:4, 3:5] = 2.0 / scale
    np.testing.assert_array_equal(decoded, expected)


def test_missing_integer_format():
    expected = np.full((6, 8), 5000, dtype=np.uint16)
    expected[0, 0] = expected[5, 7] = 0
    np.testing.assert_array_equal(make_fixture('missing', '16UC1').pixels, expected)


def test_calibration_matches_fixture():
    f = make_fixture()
    c = calibration()
    assert (c['width'], c['height']) == (f.width, f.height)
    assert c['frame_id'] == f.frame_id
    assert c['stamp_ns'] == f.stamp_ns
    assert (c['fx'], c['fy'], c['cx'], c['cy']) == (8.0, 8.0, 3.5, 2.5)
    assert c['distortion'] == (0.0,) * 5


@pytest.mark.parametrize('name,encoding', [
    ('unknown', '32FC1'), ('uniform', 'unknown'), ('invalid', '16UC1'),
])
def test_unsupported_requests(name, encoding):
    with pytest.raises(ValueError):
        make_fixture(name, encoding)


def test_repeatable_independent_images():
    a = make_fixture('patch')
    b = make_fixture('patch')
    assert a.data == b.data
    assert not np.shares_memory(a.pixels, b.pixels)
    assert not a.pixels.flags.writeable
