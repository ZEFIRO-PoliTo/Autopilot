# Experimental Message Contracts

Status: Proposed - pending team review.
Task: T02
Scope: synthetic and offline perception experiments.

The reference zefiro_demo interfaces remain unchanged.
No hardware or flight-control commands are produced.

## 1. Standard ROS 2 interfaces

Use existing ROS 2 message definitions:

- sensor_msgs/msg/Image
- sensor_msgs/msg/CameraInfo
- std_msgs/msg/Header

PointCloud2 is optional for offline visualization.
No custom message package is required at this stage.

## 2. Proposed experimental topics

| Topic | Message |
| --- | --- |
| /zefiro/experimental/depth/image | sensor_msgs/msg/Image |
| /zefiro/experimental/depth/camera_info | sensor_msgs/msg/CameraInfo |

Producer: synthetic depth generator.
Consumer: offline validation and processing tools.

## 3. Depth representation

Initial synthetic format: 32FC1.
Unit: metres along the camera optical Z axis.

Invalid or missing measurements must not be
interpreted as valid observations.

The synthetic dataset uses NaN for missing values.
Non-finite values must be explicitly handled.

Future driver encodings and units must be verified
against the actual hardware configuration.

## 4. Image metadata

Validate:

- Width and height.
- Encoding.
- Row length in bytes.
- Byte order.
- Data buffer size.
- Acquisition timestamp.
- Optical frame identifier.

The image and associated calibration must be
consistent.

## 5. Synthetic calibration

Use CameraInfo to describe the synthetic camera.

Document the selected image dimensions and
calibration assumptions.

Synthetic calibration values are test fixtures,
not measurements of the Orbbec Gemini 336L.

## 6. Timestamp semantics

Header stamp represents acquisition time.

For synthetic image and calibration pairs,
use the same acquisition stamp and frame identifier.

Arrival time and processing time are separate
quantities and must not replace acquisition time.

## 7. Communication

Proposed initial synthetic QoS:

- Reliable.
- Volatile.
- Keep last, depth 5.

This is a provisional testing configuration.
Actual sensor QoS must be inspected independently.

## 8. Dependencies

Initial numerical library: NumPy.

OpenCV, SciPy and cv_bridge are not required
for the initial synthetic fixtures.

Declare dependencies in the package manifest
when their implementation is introduced.

## 9. Acceptance tests

- Standard message imports succeed.
- Image metadata is consistent with its buffer.
- Synthetic values preserve documented units.
- Missing values are distinguishable.
- Image and calibration metadata agree.
- Invalid test fixtures are identified.
- All existing regression tests pass.

## 10. Open decisions

- Real camera encoding and calibration.
- Actual sensor QoS compatibility.
- Benchmark results.
- Final package separation.
- Team review.

## References

- ROS REP 118: Depth Images.
  https://reps.openrobotics.org/rep-0118/

- ROS 2 Jazzy standard message definitions.

- ZEFIRO architecture.md.
- ZEFIRO architecture_decisions.md.
