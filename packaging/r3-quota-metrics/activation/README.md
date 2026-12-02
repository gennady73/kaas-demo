# R3-05 monitoring-only activation — prepared, not deployed

This is a local, disabled change package. It does not register an Application, sync resources or authorize workloads. All client Jobs must remain suspended; deletion, prune, automated sync and external notifications remain disabled. Disabled filenames and selection flags are preparation conventions, not an admission control: do not apply or sync these files under the current instruction.

## Pinned change and ownership

| Item | Forward | Rollback |
|---|---|---|
| Existing Application | `openshift-gitops/kaas-demo-observability` | Same owner |
| Git revision | `575a90f8da7be22b696b335d186c4d60ce8fd6a1` | `5610bfa484b13599e3218b1bcdb366769deba13d` |
| Existing path | `qualification/r3/r3-03/activation-execution/candidate/broker-scrape` | Same path |
| Inline Kustomize patch | Test original metrics bytes, then replace with corrected rules | Removed; restore exact captured source |
| Rendered resources | Existing ConfigMap and unchanged PodMonitor | Same two resources |

The corrected quota rules are published at575a90f, but the existing broker-scrape source still contains health-only rules at that commit. Simply repinning to575a90f would not enable quota metrics. The forward Application therefore includes a single ConfigMap-targeted inline patch with the exact corrected bytes. The combination of immutable Git SHA and reviewed inline patch is the desired source; the SHA alone is insufficient. Publish this activation package before later execution so its inline patch and receipts also have a reviewable publication revision.

This concrete source strategy supersedes the older parent package README's proposal to edit the owning source file in a future commit. The original package/evidence remain unchanged. No second owner, new AppProject, live source-file edit, broker configuration change or new PodMonitor is required. Argo CD release3.5 documents [inline Kustomize patches](https://argo-cd.readthedocs.io/en/release-3.5/user-guide/kustomize/#patches); installed repo-server rendering is still a future readiness check.

## Package contents and local validation

- `forward/` and `rollback/`: complete desired Application manifests for review and guarded JSON patches for a later authorized change. Prefer the guarded patches after fresh comparison; do not blindly apply the full manifests.
- `source-snapshots/`: exact published source files at each revision and the previously captured owner spec/UID. These are historical evidence, not current health.
- `selection.disabled.json`: source pins, content hashes and disabled gates.
- `evidence/`: local baseline/forward/rollback renders, validation results and file fingerprints.
- `validate_offline.py`: local `oc kustomize` rendering and guard checks; no Kubernetes API or workload calls.

Reproduce from the repository root with `python3 packaging/r3-quota-metrics/activation/validate_offline.py` (Python3, PyYAML and local oc required). Validation passed: two resources, exactly one field changed, PodMonitor unchanged, exact rollback, and rejection of owner/spec/source-content drift. This does not rerun the previously passed67 exporter checks or4 offline safety tests. It reuses their corrected byte-identical payload. It does not exercise the installed vendor exporter, operator or Argo renderer.

## Future activation procedure — NOT executed or authorized here

1. Publish/review this package; preserve its source575a90f and rollback5610bfa pins. Obtain monitoring-only activation authority. Recheck current Argo version/schema and its generated manifest diff using the complete proposed source, including the inline patch. Stop if renderer/version behavior differs.
2. Refresh TLS/identity and read-only health. Require Kafka Ready, healthy ISR/quorum, healthy existing scrape targets/health metrics, no simultaneous operator/broker change, unchanged images, all held client Jobs suspended and zero active client Jobs. Do not alter historical terminal Jobs to force a suspension flag.
3. Compare the existing Application UID and entire spec to the captured snapshot. Compare the existing ConfigMap UID `a7abfe2d-ece7-42ac-9e0b-66393912813e` and decoded metrics content hash `fcf1aa0f25fbd2b5f761cf631f3ab6c2f5976eac451335e0faaef51038143314`. Also check PodMonitor and generated broker metrics for drift. Record fresh Pod UIDs/restarts, configuration hashes, Job states and scrape error/reload counters. Any drift stops execution for review, rather than updating guards automatically.
4. Review the generated resource diff: only `kaas-kafka/kaas-dev-r3-jmx-metrics` data.metrics.yml may differ. No Kafka CR, quota, ACL, topic, network, RBAC, resource or PodMonitor change. No destructive resource/hook operation. The JSON patch tests owner UID and exact spec atomically before replacing only spec.source; it deliberately avoids a stale resourceVersion guard, since status updates change it.
5. After authority, use the forward guarded patch on the existing Application. Keep auto-sync absent and FailOnSharedResource=true. Confirm its complete source matches the reviewed forward manifest. Manually sync only the named ConfigMap, with prune disabled; do not use a broader sync-all operation. Pin plus inline patch must both survive into the reviewed operation.
6. Observe for at most10 minutes: operator propagation into all three broker ConfigMaps, file projection, exporter reload success/errors, preserved health metrics and healthy/fresh Prometheus scrapes on each broker. Check broker UID/restart/configuration-hash and held Job preservation. No producer/consumer traffic, sensor warm-up, test emails, live rules or restart fallback is authorized by monitoring-only activation.
7. Save sanitized before/after evidence and close the activation record. Absent idle quota sensors do not mean zero traffic/throttling and are not a qualification PASS. The later bounded quota/fairness follow-up remains separate.

## Rollout impact and stop conditions

Expected propagation is source ConfigMap → operator-generated per-broker metrics files → projected directory files → exporter reload on scrape. Zero broker restarts are expected from reviewed Strimzi0.51/JMX1.5 source and upstream local checks, not proven for the installed1.5.0.redhat-00001 runtime. All three brokers share this configuration; this is not a single-broker canary. Unexpected broker restart can affect RF2/minISR2 writes and dual-role quorum availability. Stop further actions on rollout, unhealthy Kafka/ISR/quorum, failed reload/scrape, lost health metrics, unintended diff, new active/unsuspended held clients, or failure to converge by the observation bound. Do not force a restart or enlarge the window/budget silently.

No new Pods/PVCs/resource requests. Maximum72 added quota series (4users ×6attributes ×3brokers),207,360 logical samples/day at30s, or414,720 scrape samples/day if both Prometheus replicas scrape every target. Added CPU/storage cost is unmeasured; these are sample counts, not disk guarantees. No quota budgets or alert routing change.

## Rollback — prepared, not executed

Use rollback under the later authorized change/rollback window. First compare the current Application to the exact forward spec and UID; `rollback/application-source.patch.json.disabled` fails closed on drift. Restore the original source5610bfa with no inline patch, then manually sync only the same ConfigMap without prune. Merely repinning the Application does not restore the live ConfigMap until that manual sync succeeds. Never directly edit generated broker ConfigMaps.

Require the original decoded metrics hash, original health/scrape coverage on every broker, no additional restart and unchanged held Jobs. Rollback removes the extra quota rules/series as scrapes age out; it restores the captured two health mappings, not a prior unrelated cluster snapshot. If the Application has drifted, stop and review rather than force a replacement. If health cannot recover without disruptive intervention, seek separate authority. No delete, restart, budget increase, external notification or workload execution is included.

## Remaining acceptance

No fresh sandbox readiness was claimed here. Publish/review this package, obtain activation authority, then verify the installed renderer and monitoring-only runtime propagation. Only after that can the separately bounded producer-pressure measurement distinguish byte versus request quota throttling. R3-05 remains partial.
