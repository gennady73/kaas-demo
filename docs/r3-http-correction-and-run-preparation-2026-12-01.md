# HTTP TLS correction validation and bounded run preparation — December 1

**R3-HTTP-OFF-01 is resolved offline. Only the two previously failed cases ran; both passed, with zero failures/errors.** No live service, OpenShift API or Kafka request was made. The five previously passing guard cases were not repeated.

The original seven-case receipt (5pass/2errors), failed source bytes and first finding are unchanged. The selected harness ran with `R3_HTTP_SELECT_FAILED_ONLY=true` and a new receipt path that refused overwrite. Its `existing_tests_rerun: true` explicitly records the authorized two repetitions; `completed_HTTP_guard_cases_repeated: false` confirms the scope.

| Selected local sequence | Positive before | Negative | Positive after |
|---|---|---|---|
| HCA |404 /1404 /TLS1.3 /pinned loopback peer|1310 unknown authority|404 /1404 /TLS1.3 /pinned loopback peer|
| HHOST |404 /1404 /TLS1.3 /pinned loopback peer|1311 hostname mismatch|404 /1404 /TLS1.3 /pinned loopback peer|

Each sequence made three cold k6 invocations; only two credential-free GETs reached the local fixture, with zero negative-phase HTTP requests. Requests used only `/__kaas_r3_tls_probe__`. The production JavaScript and Python supervisor hashes did not change. The fixture substitutes loopback allowance, ephemeral port and synthetic CA paths only; it runs the actual phase supervisor and exact cached k6 binary0174513d (Go1.26.4/k6v1.7.1). These are phase-level tests, not a full supervisor-main/Job/admission or sandbox sink test. Typed hostname rejection does not prove the negative chain was accepted; the Go verification-order limitation remains.

[Selected result](../packaging/r3-http-tls-probe/evidence/correction-two-case-2026-12-01/result.json), [exact invocation/source fingerprints](../packaging/r3-http-tls-probe/evidence/correction-two-case-2026-12-01/invocation.json), and [finding resolution](../packaging/r3-http-tls-probe/evidence/correction-resolution-2026-12-01.json) distinguish observed fixture responses from the earlier inspected-source explanation.

The [bounded run package](../packaging/r3-http-run-5905484/README.md) prepares **HCA first**, with HHOST separately disabled and no automatic follow-on. It includes two suspended runtime bundles, source pin5905484708f8e2bef22cb7754dd129e85eda4d0c, finite execution/stop/evidence records, a readiness checklist, and an offline static validator. Both packages remain disconnected from deployment entrypoints. Static assertions passed; no runtime suite was repeated to validate packaging.

One selected case permits one Pod, zero retries, three harmless GET invocations,20second phases/90second client/120second Job/150second observer caps;100mCPU/256Mi request and500mCPU/512Mi limit, no PVC or new image. No Secret mount, service-account token, credential header, Kafka API or topic data is allowed. Profiles keep deployment/execution/deletion/external notifications false; approval/window/backend/CA/published-package fields remain unset. No armed profile or live resource was created.

Before a later live case: publish and verify this exact package, record its immutable publication commit, obtain explicit one-case authority, and refresh the actual Ready sink/backend/CA, ten protected Jobs, policies, resources and permissions. No new preference decision is needed now. The four client Jobs were neither accessed nor changed this turn; their last observed suspended state remains the sealed ADMIN receipt. Deletion was not changed. A future run must verify these states anew rather than rely on the offline record.

Evidence and disabled configurations are included in the owning HTTP correction publication commit; publication neither executes the package nor changes cluster resources. **Seven runtime security/payload/quota items remain**; offline correction validation closes no live case. Recovery/continuity/capacity/release acceptance remain separate.

The [portable pre-publication artifact receipt](../qualification/r3/r3-02/http-offline-artifact-validation-2026-12-01.json) records the static and preservation checks.
