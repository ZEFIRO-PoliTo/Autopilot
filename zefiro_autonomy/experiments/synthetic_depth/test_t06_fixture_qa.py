"""Acceptance checks for local synthetic QA reports only."""
import json

import pytest

from t06_fixture_qa import run_case


@pytest.mark.parametrize('case,valid,status', [
    ('uniform', 48, 'COMPLETE'), ('patch', 48, 'COMPLETE'),
    ('missing', 46, 'PARTIAL'), ('invalid', 44, 'PARTIAL'),
    ('all_invalid', 0, 'UNKNOWN'),
])
def test_counts_status_and_geometry(case, valid, status):
    record = run_case(case)
    assert record['valid_count'] == valid
    assert record['invalid_count'] == 48 - valid
    assert record['valid_fraction'] == valid / 48
    assert record['status'] == status
    assert record['geometry_check'] == ({'row': 2, 'col': 3, 'passed': True} if valid else None)
    assert record['reason']


@pytest.mark.parametrize('case,status,reason', [
    ('missing_calibration', 'UNKNOWN', 'calibration metadata'),
    ('mismatched_stamp', 'FAULT', 'stamp_ns'),
    ('mismatched_frame', 'FAULT', 'frame_id'),
])
def test_rejected_pairs(case, status, reason):
    record = run_case(case)
    assert record['status'] == status
    assert reason in record['reason']
    assert all(record[key] is None for key in ('valid_count', 'invalid_count', 'valid_fraction', 'geometry_check'))


@pytest.mark.parametrize('case', ['uniform', 'patch', 'missing'])
def test_encodings_match(case):
    assert run_case(case, '16UC1') == run_case(case, '32FC1')


def test_metadata_and_strict_json():
    record = run_case('missing')
    assert record['schema_version'] == 1
    assert record['fixture_id'] == 'missing'
    assert record['acquisition_stamp'] == {'sec': 1, 'nanosec': 0}
    assert record['frame_id'] == 'synthetic_depth_optical_frame'
    assert (record['width'], record['height']) == (8, 6)
    assert json.loads(json.dumps(record, allow_nan=False)) == record


def test_unknown_case_rejected():
    with pytest.raises(ValueError):
        run_case('not_a_fixture')
