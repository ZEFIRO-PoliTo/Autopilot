"""Ideal pinhole geometry for the T03 synthetic classroom fixtures only.

No ROS transport, device access, vehicle transforms or control outputs.
"""
from dataclasses import dataclass

import numpy as np

from depth_validation import validate_depth
from synthetic_depth import calibration, make_fixture


@dataclass(frozen=True)
class SyntheticGeometry:
    """Organized XYZ array in the synthetic optical frame, in metres."""

    xyz_m: np.ndarray
    valid: np.ndarray
    frame_id: str
    stamp_ns: int


def reconstruct_fixture(fixture, camera_info):
    """Reconstruct ideal rectified fixture geometry; missing points stay NaN.

    This exercise accepts the supplied synthetic camera model only. It is not
    a decoder or calibration routine for real camera data.
    """
    depth = validate_depth(fixture, camera_info)
    reference = calibration()
    for key in ('width', 'height', 'frame_id', 'fx', 'fy', 'cx', 'cy'):
        if camera_info.get(key) != reference[key]:
            raise ValueError(f'Unsupported synthetic camera model: {key}')
    distortion = camera_info.get('distortion')
    if (not isinstance(distortion, tuple) or len(distortion) != 5
            or any(not isinstance(v, (int, float)) or isinstance(v, bool)
                   or v != 0.0 for v in distortion)):
        raise ValueError('Expected ideal rectified synthetic calibration')

    z = depth.depth_m.astype(np.float64)
    v, u = np.indices(z.shape, dtype=np.float64)
    x = (u - reference['cx']) * z / reference['fx']
    y = (v - reference['cy']) * z / reference['fy']
    xyz = np.stack((x, y, z), axis=-1)
    xyz[~depth.valid] = np.nan
    xyz.setflags(write=False)
    return SyntheticGeometry(xyz, depth.valid, fixture.frame_id, fixture.stamp_ns)


if __name__ == '__main__':
    for name in ('uniform', 'patch', 'missing', 'invalid'):
        result = reconstruct_fixture(make_fixture(name), calibration())
        print(f'{name}: shape={result.xyz_m.shape}, '
              f'valid={np.count_nonzero(result.valid)}, '
              f'invalid={result.valid.size - np.count_nonzero(result.valid)}')
    sample = reconstruct_fixture(make_fixture('patch'), calibration())
    print('patch pixel (row=2, col=3), XYZ [m]:', sample.xyz_m[2, 3])
