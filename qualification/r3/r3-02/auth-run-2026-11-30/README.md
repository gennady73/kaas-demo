# One-time AUTH runtime evidence

Entry point: [execution result](../../../../docs/r3-auth-run-result-2026-11-30.md).

`conclusion.json` records the selected PASS. `probe-result.json` is the stdout-derived result; `probe.stdout.txt` and `termination-message.json` preserve independently retrieved matching channels. `readiness/` contains fresh sanitized GET observations; `readiness-gates.json` and the archived gate correction explain checks applied before starting. `stage-error.json` preserves that local pre-run receipt-key mismatch, not a broker/test failure. `operations.json` records actual CLI calls and exit codes. `polls.json`, terminal/final Pod and Job, and protected-job receipts bind observed states. Actual imageID/SCC/SDK/profile/source identities are recorded.

`authorized-profile.json`, `authorized-run-record.json` and `registered-resources.yaml` are **historical run inputs**, not active GitOps configuration. Original published preparation remains disabled. `execution-source/` archives locally executed coordination stages as text; no credentials are embedded. No operational source is automatically enabled by this evidence directory. The one authorized attempt is complete; the new Job and all four original Jobs are suspended. Deletion stays disabled. Do not infer a new execution grant from archived armed inputs.

`custody.json` names the seven-day hold and second copy. `artifact-manifest.json` hashes the closed evidence package except itself. The shared-workspace second copy is verified against that manifest. Its absence in a standalone Git checkout is not a failed runtime test: it is a separately retained coordinator-workspace copy.
