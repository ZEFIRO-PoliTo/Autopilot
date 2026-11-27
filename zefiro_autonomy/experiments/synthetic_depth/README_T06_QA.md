# T06 — Offline fixture QA exercise

Status: preliminary, subject to team review of observation_contract_draft.md.

Run from the repository root:

```sh
python3 zefiro_autonomy/experiments/synthetic_depth/t06_fixture_qa.py
python3 -m pytest -q zefiro_autonomy/experiments/synthetic_depth/
```

The exercise reuses the unchanged T03–T05 modules. It generates local JSON
records only for the eight named synthetic cases, with numerical counts,
source metadata, diagnostic status and a fixed analytical geometry check.
Three valid fixture types are additionally compared across encodings in tests.
Missing calibration and inconsistent metadata have null counts, not zero.
No arbitrary sensor input, ROS nodes or publications are implemented here.
The report is not an operational observation or a statement of free space.
The real observation contract, ROS integration, team review and gate M2 remain
open. BUG-001 is tracked separately; no reference demo files are modified.
