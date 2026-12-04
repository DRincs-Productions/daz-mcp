# Verification record

Only the explicitly isolated `.daz-mcp-cache/experiments/daz-mcp-laboratory.duf`
scene is used by live test scripts. They refuse other scene paths.

Verified in DAZ Studio on 2026-10-28:

- Existing HTTP bridge status: running, version 2.9.0.
- Laboratory initialization and actual DUF persistence.
- Bounded scene inventory with element IDs and parent IDs.
- Numeric property batch: failure after a successful edit compensates that group;
  independent successful group remains applied; final readback and restore pass.
- Camera local position/rotation and focal length snapshot/restore round trip:
  X translation 123, Y rotation 25 degrees and focal length 85 mm; exact initial
  state readback after restore. Temporary camera removed in cleanup.
- Cache unit test: content/model invalidation, corrupt cache miss, invalid key rejection.
- Scene tracking live test: snapshot laboratory state, change XTranslate by seven
  centimeters, detect the changed node, restore the initial value and verify that
  no tracked changes remain. Scope excludes materials, morphs and visibility.

Limitations: numeric batches currently support static properties with at most one
key, not arbitrary animation, hierarchy or explicit dependency DAGs. Camera
snapshot covers six local channels and focal length, not every camera setting.
The MCP stdio entry point exposes six tools. Installation in `.venv` using the
existing Python 3.12 runtime succeeded. `scripts/test_mcp_transport.py` launched
the real stdio executable, discovered all six tools and called scene inventory
against live DAZ successfully. Python 3.15 installation failed because PyYAML
requires a compiler. Spatial measurements and AABB relations are implemented
but have not yet been tested against geometry in DAZ.

Not implemented or verified: computer vision inference, retargeting/optimization,
multicamera dashboard, viewport capture, surface/contact/collision analysis,
asset indexing and contextual scene validation. No completion claim applies to
these requirements.

Spatial calibration attempt: OBJ importer logged successful geometry import,
but the enclosing script and a subsequent inventory call stopped responding.
The result was not counted as a passing test. Only the disposable laboratory
session was force-restarted after verifying its window title; production scenes
were not open. Avoid retrying this import path without resolving the hang.
