# T03 - Synthetic depth fixtures (offline)

Status: experimental; pending reproduction and team review.
No ROS publishers, camera drivers, flight commands or hardware integration.

From the Autopilot root, using the existing Docker Python environment:

```sh
python3 zefiro_autonomy/experiments/synthetic_depth/synthetic_depth.py
python3 -m pytest -q zefiro_autonomy/experiments/synthetic_depth/test_synthetic_depth.py
```

Requires NumPy and pytest. These are standalone experiments, not a new ROS
package. No changes to the original package manifest or launch files.

## Fixtures and expected values

All images are 8 columns by 6 rows. Pixel indices are zero-based.

| Name | Expected samples |
| --- | --- |
| uniform | All 48 samples are 5 m |
| patch | Four samples in rows 2–3, columns 3–4 are 2 m; the other 44 are 5 m |
| missing | Two corner samples are missing, all other 46 are 5 m |
| invalid | First four samples of row zero are 0, -1, +infinity, -infinity; remaining 44 are 5 m |

Primary format: 32FC1 (metres, IEEE float32), with NaN for missing values.
Secondary format example: 16UC1 (millimetres, unsigned 16-bit), zero for
missing values; the malformed float scenario is not available in this format.
Both are tightly packed, little-endian, with explicit row size. 32FC1 uses
32 bytes per row and 192 bytes total; 16UC1 uses 16 and 96 bytes respectively.
The tests cover storage, not a general-purpose decoder or validation filter.

The optical frame name and fixed timestamp are synthetic metadata, not a
clock reading. Illustrative ideal rectified calibration: fx=fy=8 pixels,
cx=3.5, cy=2.5, zero distortion. No physical calibration is implied.

## Acceptance and limitations

The tests compare generated samples and metadata with known expectations,
check byte round trips and unsupported requests, and verify repeatability.
Malformed samples are deliberately preserved for later validation exercises.
No real sensor noise, optics, range, performance, ROS transport or detection
capability is established by these fixtures. The 16UC1 example is not an
assertion about the actual camera. No generated datasets need to be committed.
Run the existing build, test and smoke checks separately to retain the baseline.
