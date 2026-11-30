# Evidence-client CA and hostname candidates

**Disabled source candidate. First behavioral run:5passed,2errors; positive-control contract corrected offline and NOT_RETESTED. No live validation.** No image build or deployment was performed. This package addresses the existing HCA/HHOST rows; it creates no new qualification requirement.

The R2 client imports `k6/http`; the sink server is Python. The selected image contains the exact native k6 binary SHA256 `0174513d51947fb65aa17ae70f85fea19f7ed5a605aae0ca6d016d8e1cd94cc0` (use the complete value in the profiles), built with Go1.26.4 and k6 v1.7.1. The cached matching binary was inspected through build metadata, not executed. Typed error mappings1310/1311, fixed-host resolution, raw logging and Linux trust environment handling were checked in those exact cached source versions; their hashes are in `evidence/inspected-source.json`.

Each case proposes three cold k6 processes: valid before / one negative / valid after, at most one credential-free read-only GET each. Both hostnames map to the same fresh Ready sink Pod IP. Requests target only `/__kaas_r3_tls_probe__`; the inspected sink returns404 before any writer/owner operation. A404 with k6 error code1404, TLS information and matching remote IP is the positive control. Body/headers/error text are discarded. No event, stop, seal or export endpoint is used; no bearer or Kafka credential is mounted.

This is a proposed narrow change from the earlier TLS-only HTTP row: up to three harmless unknown-path GET invocations permit testing the actual k6 HTTP stack. It is not live authority or an observed result. A future run must select this concrete contract rather than silently execute a different TLS-only claim.

HCA uses an unrelated CA only in its negative child. `SSL_CERT_FILE` and an empty read-only `SSL_CERT_DIR` isolate the Linux Go trust roots per cold process. No current workload trust store or CA is edited. HHOST uses the real service CA with the deliberate wrong hostname. **Go checks hostname before chain construction:** typed hostname rejection alone is not evidence that the negative chain passed. Correct-name/CA controls on the same selected backend establish trust viability; no `chain_accepted=true` is invented for the negative. k6 does not export the negative peer certificate here, so this does not claim the Java probe's same-leaf evidence.

## Containment and acceptance

- Source/profile/image/binary/CA hashes, explicit owner authority, immutable commit, fresh private IPv4/PodUID/ServiceUID binding, maximum600second arming window and disabled-by-default execution gates.
- One new suspended Job per case, no retries/backoff, one Pod;90second client/20second phase/120second Job limits. Requests100mCPU/256Mi; limits500m/512Mi. No PVC, Secret, broker change or new image.
- The evidence-owner Pod label admits only this admin-controlled source through the existing sink NetworkPolicy; it grants no API bearer permission. It avoids matching the existing broader native-client egress selector. Refresh the complete additive-policy union before interpreting reachability. This label-based policy does not prove hostile same-namespace isolation.
- Missing control, wrong-layer error, unexpected negative success, source/pin/trust drift, output/deadline/evidence failure or incomplete termination is nonpassing. Preserve stdout/termination equality and actual image/source/exit evidence; never promote an exit0 alone.
- Raw child output is bounded in memory and discarded after selecting one canonical safe JSON event. Child process groups are contained; outer timeout and Job deadline remain independent. The new integration is not behaviorally tested.

## Next work, not executed

Review the new source, exercise its fresh behavioral cases once testing is allowed, then arm only one selected case with exact source commit, window, fresh binding and CA hash. Refresh selected sink Service/EndpointSlice/Ready Pod, public service CA, SCC/group constraints, image/binary identity, names, additive policies and all existing suspended Jobs. The current hard-coded sandbox fsGroup is historical and must match fresh namespace allocation. Verify the same PodUID/IP/ServiceUID and CA before/after; stop on drift. Preserve deletion and external-notification settings.

The manifests end in `.yaml.disabled`, are not referenced by Kustomize/ArgoCD and keep Job suspension and execution flags disabled. Do not apply or replay them during the current no-tests instruction. One new seven-case behavioral run ran after an initial socket-permission setup block with zero tests. Five cases passed; both loopback HTTP sequences stopped at their first positive control. See `evidence/first-positive-control-finding.json`. No completed existing suite or this new failed suite was rerun. Corrected source has syntax checks only; HCA/HHOST must not be deployed as qualified candidates.

## Prepared retest selection, not executed

The original failed source bytes are retained as text under `evidence/first-attempt-source/`; their hashes match the first-run receipt. A future separately authorized correction check can select only the two failed HTTP cases with `R3_HTTP_SELECT_FAILED_ONLY=true`, preserving the five completed guard cases. The harness refuses to overwrite a receipt and identifies repetitions explicitly. No selected case or other test was executed to prepare this support; the current no-rerun instruction still applies.
