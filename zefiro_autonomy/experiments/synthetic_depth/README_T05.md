# T05 - Ideal synthetic camera geometry

This offline exercise adds no ROS node and sends no hardware commands.
It depends on the unchanged T03 and T04 files in this directory.

The model is the fixed, ideal 8x6 synthetic camera from T03. Depth is
axial Z, in metres (ROS REP-118). Pixel indices start at zero; optical
X is right, Y down and Z forward. The ideal pinhole equations are
X=(u-cx)*Z/fx and Y=(v-cy)*Z/fy. There is no real calibration here.
The output is an organized 6x8x3 array with XYZ and a validity mask;
invalid pixels remain NaN in all three coordinates. This exercise
intentionally rejects other calibration models. No vehicle-frame
transformation, collision decision, flight interface, or sensor-quality
claim is made. The output is only for numerical verification.

## Run from the repository root

```bash
python3 zefiro_autonomy/experiments/synthetic_depth/depth_geometry.py
python3 -m pytest -q zefiro_autonomy/experiments/synthetic_depth/
```

Expected patch pixel at row 2, column 3: [-0.125, -0.125, 2.0] m.
The combined offline suite contains 57 tests (12 T03, 29 T04, 16 T05).
Run the original demo checks separately. All results require local reproduction.

References: https://reps.openrobotics.org/rep-0118/ and the ROS 2
sensor_msgs CameraInfo definition. For real rectified images the relevant
projection model must be confirmed separately; this fixture has zero
translation and no distortion.
