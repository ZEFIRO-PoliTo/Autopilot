# T06 — Technical review checkpoint

Status: PROPOSED — pending P1/P2 and Lead review.
Date: 2026-11-27.
Local checkpoint: fb066dc; original main: 62cdddd.
Scope: offline numerical QA and isolated synthetic ROS 2 transport exercises only.

## Evidence available

- 17 added files and 1178 insertions relative to local main; no tracked original files changed or removed in the supplied Git comparison.
- 45 original pytest tests and 70 experimental pytest tests passed in the user's Docker environment (Python 3.12.3, NumPy 1.26.4).
- 9 serialization and 5 offline timestamp checks passed. Generic string, Image and CameraInfo transport were demonstrated individually, with repeated publication used for Image after an initial non-reception.
- Independent rerun of the four supplied experimental ZIP archives: 70 pytest tests passed in 0.12 s (Python 3.13.5, NumPy 2.3.5). ROS 2 was not exercised in this rerun.
- Latest original demo smoke test passed in a clean shell. Earlier failures remain recorded under BUG-001; root cause is not confirmed.

## Contract review

| Item | Evidence / limitation | Proposed disposition |
| --- | --- | --- |
| Numerical validity | Finite positive synthetic samples; no physical accuracy or sensor range guarantee | Keep distinct from physical coverage |
| Geometry | Ideal fixed camera model, analytical fixture checks | Do not interpret as operational measurements |
| Timestamp | Exact matching exercised in memory, individual messages received over DDS | No claim of live paired-message integration |
| Calibration | Synthetic dictionary and serialized fields checked; no general CameraInfo decoder | Document unsupported inputs; no real-camera acceptance |
| Report fields | Version 1 JSON diagnostic records with explicit null values | QA only; not a released ROS interface |
| Status | COMPLETE/PARTIAL/UNKNOWN/FAULT describe synthetic data validity | Never equate COMPLETE with environmental safety |
| QA geometry result | Fixed reference point comparison; failure flag is distinct from numerical status | Reviewers should inspect both status and check result |
| Shutdown | Intermittent failure in original smoke harness | Keep BUG-001 open, separate from numerical changes |

## Review decisions to record

- P1/P2: verify claims and repeat the existing offline checks independently.
- Lead: approve or request changes to the draft semantics and scope.
- Distinguish the existing QA draft from the W03 observation deliverable. The latter is not implemented or approved by this review.
- Do not connect this QA output to operational decision/control topics or hardware.
- Keep the existing branch and original demo unchanged during review.

## Gate status

- Offline QA evidence: available.
- Independent team review: pending.
- Final interface contract: pending.
- W03 integrated ROS node and acceptance evidence: not completed.
- M2: not approved; do not mark as closed on the basis of this checkpoint.
- BUG-001: OPEN.

## Reproduction (existing local checkout, Docker)

    git status --short
    git rev-parse --short HEAD
    python3 -m pytest -q zefiro_autonomy/experiments/synthetic_depth/
    python3 zefiro_autonomy/experiments/ros_transport_checks/t06_serialization_check.py
    python3 zefiro_autonomy/experiments/ros_transport_checks/t06_timestamp_check.py

Expected for the checkpoint: 70 pytest tests, 9 serialization checks, 5 timestamp checks. The original 45 tests and smoke test are separate regression evidence. Any failures must be recorded, not silently retried away.

## Review sign-off (to be completed by the team)

Reviewer P1: pending
Reviewer P2: pending
Lead decision: pending
Date / reviewed commit: pending
Requested changes / open issues: pending
