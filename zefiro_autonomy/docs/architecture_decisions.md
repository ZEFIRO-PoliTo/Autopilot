# Autopilot Architecture Decision Records

## Document status

Status: Proposed - pending team review.

Baseline commit:
62cdddda5131ce297a7ac90e0c9689a44bb9cb2f

Scope: synthetic and offline prototyping.
No real flight control is authorized by this document.

## ADR-001 - Preserve the reference demo

Decision:
Keep the existing zefiro_demo package operational.

Alternatives:
- Replace the existing implementation.
- Extend the system incrementally.

Rationale:
Preserve the verified baseline and avoid regressions.

Acceptance:
All 45 existing tests and the smoke test must pass.

## ADR-002 - Separate algorithms from ROS communication

Decision:
Keep numerical algorithms independent from ROS nodes.

Rationale:
Enable deterministic unit testing and simplify debugging.

Acceptance:
Core functions can be tested without launching ROS nodes.

## ADR-003 - Preserve regression tests

Decision:
Keep all existing tests and add tests for new behavior.

Rationale:
New functionality must not break verified behavior.

Acceptance:
No existing regression test fails.

## ADR-004 - Incremental modularization

Decision:
Define logical responsibilities before creating new packages.

Alternatives:
- Single package.
- Distributed packages.
- ROS 2 components.

Rationale:
Avoid premature complexity and unnecessary communication.

Acceptance:
Review interfaces before splitting the package.
Compare alternatives through reproducible benchmarks.

## ADR-005 - Interface contracts

Decision:
Document interfaces before implementing new modules.

Each contract must specify:
- Message type and units.
- Coordinate frame, when applicable.
- Timestamp semantics.
- Validity and missing-data representation.
- Producer and consumer.
- QoS requirements.

Acceptance:
Each proposed interface has a documented validation test.

## ADR-006 - Separate diagnostics

Decision:
Keep logging and visualization separate from numerical
processing.

Rationale:
Diagnostic operations should not interfere with processing.

Acceptance:
Compare offline processing with diagnostics enabled
and disabled.

## ADR-007 - Evidence-based optimization

Decision:
Select implementations using measured performance.

Metrics:
- Processing latency.
- CPU and memory usage.
- Data loss.
- Numerical accuracy.
- Reproducibility.

Rationale:
Avoid unnecessary complexity and premature optimization.

Acceptance:
Benchmark results are documented before selecting
an optimized implementation.

## ADR-008 - Progressive validation

Decision:
Start with synthetic data, offline tests and mock outputs.

Rationale:
Isolate software errors from hardware-related problems.

Acceptance:
Synthetic scenarios and mock interfaces are reproducible.

Hardware integration and flight-control validation
require separate approval and experimental evidence.

## Open items

- Confirm completion of the original P1-P5 tasks.
- Obtain team approval of the proposed architecture.
- Review message contracts.
- Verify hardware and software compatibility.
- Complete comparative benchmarks.
- Reproduce the baseline on other team environments.

## Baseline evidence

- Ubuntu 24.04.5 LTS.
- ARM64 architecture.
- ROS 2 Jazzy.
- Python 3.12.3.
- 45 automated tests passed.
- Zero test failures.
- Smoke test passed.
- Clean working tree before development.
