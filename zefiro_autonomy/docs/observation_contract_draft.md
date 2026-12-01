# T06 — Synthetic observation contract (draft)

Status: PROPOSED — pending Lead and P1/P2 review.
Basis: T02 message_contracts.md; T03–T05 offline fixtures; W03 plan, Rev. 3.0.
Scope: numerical verification and ROS 2 message transport experiments with ideal synthetic images only.
This addendum does not supersede T02 or modify the reference zefiro_demo.

## 1. Input contract

| Topic | ROS 2 type |
| --- | --- |
| /zefiro/experimental/depth/image | sensor_msgs/msg/Image |
| /zefiro/experimental/depth/camera_info | sensor_msgs/msg/CameraInfo |

The initial fixture is an ideal, tightly packed, little-endian 8 x 6 image.
32FC1 represents axial Z in metres; the T03 16UC1 fixture uses millimetres.
The two messages must have equal acquisition stamps and equal nonempty optical frame IDs.
Image dimensions, step, byte order, buffer size, encoding and calibration must agree with the supported fixture.
The ideal rectified projection has zero translation, identity rectification and no distortion. The current numerical implementation is not a general CameraInfo decoder.
Unsupported layouts, binning, ROI and calibration are outside the initial exercise and must not silently be treated as valid.

## 2. Proposed observation for synthetic QA

This is a logical schema, not a released ROS message definition.
The transport, topic and package layout are pending review. An experimental QA output must be kept separate from operational topics and must not be consumed by flight-control or decision components.

| Field | Logical type | Meaning |
| --- | --- | --- |
| schema_version | integer | Initial draft version 1 |
| fixture_id | string | Known synthetic test case identifier |
| acquisition_stamp | sec, nanosec | Copy of source image stamp; never processing time |
| frame_id | string | Source optical frame; not a vehicle frame |
| width, height | integer | Supported image dimensions |
| valid_count | integer or null | Number of numerically valid fixture samples |
| invalid_count | integer or null | Number of numerically invalid fixture samples |
| valid_fraction | number or null | valid_count / total pixels, not physical coverage or confidence |
| status | enum | COMPLETE, PARTIAL, UNKNOWN, FAULT (synthetic data QA only) |
| reason | string | Explicit diagnostic reason for status |
| geometry_check | record or null | Offline comparison of a preselected fixture pixel against an analytical reference; not an obstacle estimate |

A QA result may be COMPLETE only when all fixture samples are numerically valid, PARTIAL when some are invalid, UNKNOWN when all samples are invalid or a required input is missing, and FAULT for an unsupported or inconsistent input pair. These statuses describe test data completeness, not environmental safety.
For missing or structurally rejected inputs, counts and fractions are null where unavailable; a null is not a zero measurement. Never fabricate a timestamp or frame; absent source metadata is explicitly unavailable. No claim about unobserved space, free space, physical coverage or real sensor reliability follows from these fields.

## 3. Expected offline fixture results

| Fixture | Valid | Invalid | QA status |
| --- | ---: | ---: | --- |
| uniform | 48 | 0 | COMPLETE |
| patch | 48 | 0 | COMPLETE |
| missing | 46 | 2 | PARTIAL |
| invalid | 44 | 4 | PARTIAL |
| entirely invalid (new test case) | 0 | 48 | UNKNOWN |
| missing calibration (new test case) | — | — | UNKNOWN |
| mismatched acquisition metadata (new test case) | — | — | FAULT |

The first four counts have already been reproduced in the offline T04/T05 exercises; the last three are proposed integration acceptance cases, not test results. Geometry in T05 is expressed in the ideal camera optical frame (X right, Y down, Z forward). The existing analytical fixture checks remain offline.

## 4. Review decisions

- Select a versioned transport for QA only. A JSON test record can be useful for offline inspection, but it does not supply a typed ROS interface. A custom interface introduces package/build and maintenance costs and is not approved by this draft.
- Agree on message pairing, metadata rejection and missing-input representation before any new ROS package is introduced.
- Confirm which metrics are testable: numerical valid fraction is not geometric coverage or sensor quality.
- Keep the original demo, launch and scripts unchanged. BUG-001 is open; successful retries do not prove shutdown is fixed.
- The W03 operational observation, real geometry/coverage semantics and downstream integration remain outside this QA draft and are not accepted by it.

## 5. Acceptance of this draft

- Review by P1 and approval by Lead; record decisions and schema version.
- Reproduce the 57 offline tests and original 45 regression tests; report the smoke test separately, including any failure.
- Demonstrate synthetic message metadata preservation and rejection of inconsistent pairs before considering a ROS transport experiment complete.
- No real sensor, vehicle-frame transformation, safety decision, control output, or claim of flight readiness.

References: T02 message_contracts.md; T04 README_T04.md; T05 README_T05.md; ZEFIRO_W03.pdf (Rev. 3.0); installed ROS 2 Jazzy Image and CameraInfo definitions.
