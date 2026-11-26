"""Validate T03 offline fixtures, without ROS, hardware or control outputs.

This is a numerical validity check, not a sensor-quality or obstacle test.
"""
from dataclasses import dataclass
from numbers import Integral

import numpy as np

from synthetic_depth import DepthFixture, calibration, make_fixture


_FORMATS = {
    '32FC1': (np.dtype('<f4'), 'm', 1.0),
    '16UC1': (np.dtype('<u2'), 'mm', 0.001),
}


@dataclass(frozen=True)
class ValidatedDepth:
    """Independent read-only arrays in metres and numerical validity mask."""

    depth_m: np.ndarray
    valid: np.ndarray

    @property
    def valid_count(self):
        return int(np.count_nonzero(self.valid))

    @property
    def invalid_count(self):
        return self.valid.size - self.valid_count


def validate_depth(fixture, camera_info):
    """Check the T03 fixture contract and normalize valid values to metres.

    Reject malformed or missing image/calibration metadata with ValueError.
    Retain finite, strictly positive depth samples; replace other samples by
    NaN in the *new* array and mark them False. Never modify the source.
    This deliberately supports only the tightly packed little-endian T03
    representation and the matching ideal synthetic calibration metadata.
    It does not decode arbitrary sensor_msgs/Image buffers or validate time
    freshness, physical range, real camera calibration or measurement accuracy.
    """
    if not isinstance(fixture, DepthFixture):
        raise ValueError('A T03 DepthFixture is required')
    if not isinstance(camera_info, dict):
        raise ValueError('Synthetic calibration metadata is required')
    if fixture.encoding not in _FORMATS:
        raise ValueError('Unsupported encoding')
    dtype, unit, scale = _FORMATS[fixture.encoding]
    pixels = fixture.pixels
    if not isinstance(pixels, np.ndarray) or pixels.ndim != 2 or not pixels.size:
        raise ValueError('Expected a nonempty two-dimensional image')
    if pixels.dtype != dtype or not pixels.flags.c_contiguous:
        raise ValueError('Unexpected dtype, byte order or array layout')
    if fixture.unit != unit or fixture.metres_per_unit != scale:
        raise ValueError('Encoding and units disagree')
    if not isinstance(fixture.frame_id, str) or not fixture.frame_id.strip():
        raise ValueError('Missing optical frame identifier')
    if (isinstance(fixture.stamp_ns, bool)
            or not isinstance(fixture.stamp_ns, Integral)
            or fixture.stamp_ns < 0):
        raise ValueError('Invalid acquisition timestamp')
    for key, value in (('width', fixture.width), ('height', fixture.height),
                       ('frame_id', fixture.frame_id), ('stamp_ns', fixture.stamp_ns)):
        if camera_info.get(key) != value:
            raise ValueError(f'Image/calibration mismatch: {key}')
    # All T03 fixtures describe an ideal rectified camera. No physical
    # calibration is inferred from these numbers.
    for key in ('fx', 'fy', 'cx', 'cy'):
        value = camera_info.get(key)
        if (isinstance(value, (bool, np.bool_))
                or not isinstance(value, (int, float, np.integer, np.floating))
                or not np.isfinite(value)):
            raise ValueError(f'Invalid synthetic calibration: {key}')
        if key in ('fx', 'fy') and value <= 0:
            raise ValueError(f'Invalid synthetic calibration: {key}')

    depth_m = pixels.astype(np.float32, copy=True)
    if fixture.encoding == '16UC1':
        depth_m /= np.float32(1000.0)
    valid = np.isfinite(depth_m) & (depth_m > 0)
    depth_m[~valid] = np.nan
    depth_m.setflags(write=False)
    valid.setflags(write=False)
    return ValidatedDepth(depth_m, valid)


if __name__ == '__main__':
    for name in ('uniform', 'patch', 'missing', 'invalid'):
        result = validate_depth(make_fixture(name), calibration())
        print(f'{name}: valid={result.valid_count}, invalid={result.invalid_count}')
