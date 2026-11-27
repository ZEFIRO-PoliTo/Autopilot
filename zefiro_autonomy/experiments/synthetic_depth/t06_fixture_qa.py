"""T06 test-only QA reports from named, ideal synthetic fixtures.

No ROS node, topic, device input, vehicle transform or decision output.
Reports are numerical test evidence, not operational observations.
"""
from dataclasses import replace
import json

import numpy as np

from synthetic_depth import calibration, make_fixture
from depth_geometry import reconstruct_fixture


CASES = ('uniform', 'patch', 'missing', 'invalid', 'all_invalid',
         'missing_calibration', 'mismatched_stamp', 'mismatched_frame')


def run_case(case, encoding='32FC1'):
    """Exercise a named classroom fixture; return a local QA record."""
    if case not in CASES:
        raise ValueError(f'Unsupported QA case: {case}')
    if encoding not in ('32FC1', '16UC1'):
        raise ValueError('Unsupported fixture encoding')
    if encoding == '16UC1' and case not in ('uniform', 'patch', 'missing'):
        raise ValueError('This QA case requires 32FC1')
    fixture = make_fixture(case if case in CASES[:4] else 'uniform', encoding)
    info = calibration()
    if case == 'all_invalid':
        fixture = replace(fixture, pixels=np.full((6, 8), np.nan, dtype='<f4'))
    elif case == 'missing_calibration':
        info = None
    elif case == 'mismatched_stamp':
        info['stamp_ns'] += 1
    elif case == 'mismatched_frame':
        info['frame_id'] = 'different_test_frame'

    sec, nanosec = divmod(fixture.stamp_ns, 1_000_000_000)
    report = dict(schema_version=1, fixture_id=case,
                  acquisition_stamp=dict(sec=sec, nanosec=nanosec),
                  frame_id=fixture.frame_id, width=fixture.width,
                  height=fixture.height, valid_count=None, invalid_count=None,
                  valid_fraction=None, status=None, reason=None,
                  geometry_check=None)
    try:
        geometry = reconstruct_fixture(fixture, info)
    except ValueError as exc:
        if case not in ('missing_calibration', 'mismatched_stamp', 'mismatched_frame'):
            raise
        report.update(status='UNKNOWN' if info is None else 'FAULT', reason=str(exc))
        return report

    if case in ('missing_calibration', 'mismatched_stamp', 'mismatched_frame'):
        raise AssertionError('Malformed test pair was unexpectedly accepted')
    count = int(np.count_nonzero(geometry.valid))
    total = int(geometry.valid.size)
    status = 'UNKNOWN' if count == 0 else 'COMPLETE' if count == total else 'PARTIAL'
    reasons = {'UNKNOWN': 'No numerically valid fixture samples',
               'COMPLETE': 'All fixture samples numerically valid',
               'PARTIAL': 'Some fixture samples numerically invalid'}
    report.update(valid_count=count, invalid_count=total-count,
                  valid_fraction=count/total, status=status, reason=reasons[status])
    if count:
        # A fixed analytical reference for an ideal test fixture, not a search
        # for objects or an estimate of clearance.
        expected = [-0.125, -0.125, 2.0] if case == 'patch' else [-0.3125, -0.3125, 5.0]
        passed = bool(np.allclose(geometry.xyz_m[2, 3], expected, rtol=0, atol=1e-12))
        report['geometry_check'] = dict(row=2, col=3, passed=passed)
    return report


if __name__ == '__main__':
    for case in CASES:
        print(json.dumps(run_case(case), allow_nan=False, sort_keys=True))
