# Evidence-client CA and hostname candidates

**Disabled source candidate. R3-HTTP-OFF-01 correction validated offline: only the two previously failed HCA/HHOST sequences repeated, both passed. The five completed guards were not rerun. No live validation.** No image build or deployment was performed. This package addresses the existing HCA/HHOST rows; it creates no new qualification requirement.

The R2 client imports `k6/http`; the sink server is Python. The selected image contains the exact native k6 binary SHA256 `0174513d51947fb65aa17ae70f85fea19f7ed5a605aae0ca6d016d8e1cd94cc0` (use the complete value in the profiles), built with Go1.26.4 and k6 v1.7.1. The cached matching binary was initially inspected through build metadata and was subsequently executed only for the two authorized local correction sequences. Typed error mappings1310/1311, fixed-host resolution, raw logging and Linux trust environment handling were checked in those exact cached source versions; their hashes are in `evidence/inspected-source.json`.

Each case proposes three cold k6 processes: valid before / one negative / valid after, at most one credential-free read-only GET each. Both hostnames map to the same fresh Ready sink Pod IP. Requests target only `/__kaas_r3_tls_probe__`; the inspected sink returns404 before any writer/owner operation. A404 with k6 error code1404, TLS information and matching remote IP is the positive control. Body/headers/error text are discarded. No event, stop, seal or export endpoint is used; no bearer or Kafka credential is mounted.

This is a proposed narrow change from the earlier TLS-only HTTP row: up to three harmless unknown-path GET invocations permit testing the actual k6 HTTP stack. It is not live authority or an observed result. A future run must select this concrete contract rather than silently execute a different TLS-only claim.

HCA uses an unrelated CA only in its negative child. `SSL_CERT_FILE` and an empty read-only `SSL_CERT_DIR` isolate the Linux Go trust roots per cold process. No current workload trust store or CA is edited. HHOST uses the real service CA with the deliberate wrong hostname. **Go checks hostname before chain construction:** typed hostname rejection alone is not evidence that the negative chain passed. Correct-name/CA controls on the same selected backend establish trust viability; no `chain_accepted=true` is invented for the negative. k6 does not export the negative peer certificate here, so this does not claim the Java probe's same-leaf evidence.

## Containment and acceptance

- Source/profile/image/binary/CA hashes, explicit owner authority, immutable commit, fresh private IPv4/PodUID/ServiceUID binding, maximum600second arming window and disabled-by-default execution gates.
- One new suspended Job per case, no retries/backoff, one Pod;90second client/20second phase/120second Job limits. Requests100mCPU/256Mi; limits500m/512Mi. No PVC, Secret, broker change or new image.
- The evidence-owner Pod label admits only this admin-controlled source through the existing sink NetworkPolicy; it grants no API bearer permission. It avoids matching the existing broader native-client egress selector. Refresh the complete additive-policy union before interpreting reachability. This label-based policy does not prove hostile same-namespace isolation.
- Missing control, wrong-layer error, unexpected negative success, source/pin/trust drift, output/deadline/evidence failure or incomplete termination is nonpassing. Preserve stdout/termination equality and actual image/source/exit evidence; never promote an exit0 alone.
- Raw child output is bounded in memory and discarded after selecting one canonical safe JSON event. Child process groups are contained; outer timeout and Job deadline remain independent. The two selected phase sequences passed locally; this does not exercise full supervisor main/Job/evidence/admission integration.

## December 1 correction validation

`evidence/correction-two-case-2026-12-01/` records exactly the two previously failed cases selected with `R3_HTTP_SELECT_FAILED_ONLY=true`. Both passed in the local synthetic TLS fixture using the exact pinned cached k6 binary. Positive controls now actually observed404/error1404, TLS1.3 and loopback peer; negative HCA1310 and HHOST1311 preceded a successful final control. Each sequence had three client invocations and exactly two received harmless GETs; no negative HTTP request reached the fixture server. No sandbox access or Kafka request occurred. Five earlier guard cases were not repeated. Preserve the original5pass/2error first-attempt receipt and source archive.

The fixture changes only host allowance, ephemeral port and trust file paths; production source hashes stayed unchanged. These tests call the real phase supervisor with the actual k6/http stack; they do not exercise full supervisor main, Kubernetes admission, actual sink trust or CNI. The result's `existing_tests_rerun: true` explicitly records the authorized two failed-case repetitions, not a repeat of the five passing guards. R3-HTTP-OFF-01 is closed for the offline positive-control contract; HCA/HHOST live qualification remains open.

## Bounded run prepared, not executed

See `../r3-http-run-5905484/README.md` for the finite disabled execution/stop/evidence plan, source commit, fresh readiness checklist and suspended runtime bundles. Wrong-CA is the proposed first case; hostname is separately disabled with no automatic follow-on. No live authority, current backend address, time window or runtime CA hash is fabricated. Refresh those only when a future case is explicitly authorized.

The `.yaml.disabled` manifests are disconnected from Kustomize/ArgoCD, keep each Job suspended and execution/deployment/deletion/external-notification flags false, and mount no Secret or service-account token. No resource was created, modified or deleted by this offline preparation. The four client Jobs were not accessed or changed.
