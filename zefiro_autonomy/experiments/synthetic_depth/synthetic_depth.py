"""Deterministic depth-image fixtures for offline image-format exercises.

No ROS nodes, camera access or control outputs. Calibration is illustrative.
"""
from dataclasses import dataclass

import numpy as np

WIDTH = 8
HEIGHT = 6


@dataclass(frozen=True)
class DepthFixture:
    """Uncompressed, tightly packed, little-endian synthetic image."""

    encoding: str
    unit: str
    metres_per_unit: float
    frame_id: str
    stamp_ns: int
    pixels: np.ndarray

    @property
    def height(self):
        return self.pixels.shape[0]

    @property
    def width(self):
        return self.pixels.shape[1]

    @property
    def step(self):
        return self.width * self.pixels.dtype.itemsize

    @property
    def is_bigendian(self):
        return 0

    @property
    def data(self):
        return self.pixels.tobytes(order='C')


def make_fixture(name='uniform', encoding='32FC1'):
    """Return a new test image, with values chosen solely for unit tests.

    32FC1 uses metres; 16UC1 uses integer millimetres and zero for missing.
    The 16UC1 fixture is a format example, not an Orbbec driver assumption.
    """
    pixels = np.full((HEIGHT, WIDTH), 5.0, dtype='<f4')
    if name == 'patch':
        pixels[2:4, 3:5] = 2.0
    elif name == 'missing':
        pixels[0, 0] = np.nan
        pixels[5, 7] = np.nan
    elif name == 'invalid':
        pixels[0, :4] = [0.0, -1.0, np.inf, -np.inf]
    elif name != 'uniform':
        raise ValueError(f'Unknown fixture: {name}')

    if encoding == '32FC1':
        unit, scale = 'm', 1.0
    elif encoding == '16UC1':
        if name == 'invalid':
            raise ValueError('The malformed float fixture requires 32FC1')
        # Fixture values are exact integer millimetres. No general converter.
        pixels = np.where(np.isnan(pixels), 0.0, pixels * 1000).astype('<u2')
        unit, scale = 'mm', 0.001
    else:
        raise ValueError(f'Unknown encoding: {encoding}')

    pixels.setflags(write=False)
    return DepthFixture(encoding, unit, scale, 'synthetic_depth_optical_frame',
                        1_000_000_000, pixels)


def calibration():
    """Return illustrative metadata for an ideal rectified test image."""
    return {
        'width': WIDTH, 'height': HEIGHT,
        'frame_id': 'synthetic_depth_optical_frame',
        'stamp_ns': 1_000_000_000,
        'fx': 8.0, 'fy': 8.0, 'cx': 3.5, 'cy': 2.5,
        'distortion': (0.0,) * 5,
    }


if __name__ == '__main__':
    for scenario in ('uniform', 'patch', 'missing', 'invalid'):
        fixture = make_fixture(scenario)
        print(f'\n{scenario}: {fixture.encoding}, {fixture.unit}, '
              f'{fixture.width}x{fixture.height}, {len(fixture.data)} bytes')
        print(fixture.pixels)
