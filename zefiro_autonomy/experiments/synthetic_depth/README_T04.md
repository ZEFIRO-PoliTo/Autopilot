# T04 — Offline input validation

Status: experimental, pending team review.

This module extends the T03 numerical exercises only. It uses the existing
`DepthFixture` class and ideal synthetic calibration, not ROS messages or a
real camera. There are no hardware connections or vehicle control outputs.

## Run from the repository root

```bash
python3 zefiro_autonomy/experiments/synthetic_depth/depth_validation.py
python3 -m pytest -q zefiro_autonomy/experiments/synthetic_depth/
```

Expected counts (valid / invalid): uniform 48 / 0, patch 48 / 0,
missing 46 / 2, invalid 44 / 4. The combined suite includes the 12 T03 tests.

## Contract

- Only the T03 little-endian, tightly packed, two-dimensional fixtures are supported.
- The encoding, units, array dtype and image/calibration metadata must agree.
- Missing or structurally malformed inputs raise `ValueError`.
- Finite positive values are numerically valid. Other values are invalid.
- `16UC1` is converted from millimetres to metres for this synthetic format.
- The result contains a new float32 array in metres and a boolean validity mask.
- Invalid output samples are NaN. The original input is not modified.
- Numerical validity is not measurement reliability or evidence of free space.

## Limits

This is not a noise-reduction algorithm, a real sensor driver, a freshness
watchdog, a geometric perception system or a safety mechanism. It does not
validate arbitrary ROS buffer metadata, sensor range, physical calibration,
or hardware performance. Real image metadata and driver behaviour require
separate verification. Do not connect this module to vehicle control.
