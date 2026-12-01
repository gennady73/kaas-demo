# Separate disabled R3 data candidate

Local implementation/preparation only; frozen successful R2 and continuity code are unchanged. Full [scope/limits](../../docs/r3-maintenance-offline-2026-12-01.md).

`native/` derives the exact R2source into `k6/x/kaasr3data`, retaining TLS/SCRAM, explicit manual commits, no application/native retries and bounded facade/quarantine behavior. Added1,000..2,097,152byte payload support,10MBaggregate/5,000IDcaps, delivery-report offsets, separate per-handle numeric broker-throttle windows, and an exclusive append/fsync metadata journal. Acknowledgement waiting is not SDK cancellation. No native client is constructed by the local tests.

`payload/adapter.mjs` and `core.mjs` are exact copies of the existing utility's pure size-capable generator. Their hashes/provenance are retained; values are synthetic ASCII, not a production compression model. `driver.mjs` uses injected callbacks; its tests exercise actual in-memory2MiB values, hashes and durable-before-commit ordering. No Kafka/HTTP module is imported by this driver. `emit-fixture.mjs` emits synthetic metadata only, never value bodies.

`entrypoint.js` always refuses execution, and its `disabledBinding` remains a non-executed binding recipe. `inspect.js` checks native-module imports only. No runtime.json, credential values, enabled Job or active manifest is shipped. A future reviewed binding must preserve source/executable/image pins, per-actor budget, current baseline, hard deadline, stop/uncertain accounting, actual raw-byte hashing, final external offset observations and evidence export/custody. No live PASS follows from compilation.

Quota schedule/statistics helpers do not supply a measured concurrent offered-load guarantee. Do not relabel a serialized payload run as producer/consumer quota enforcement or fairness. Both proposed quota acceptance and selected recovery inputs stay explicit rather than being silently accepted here.
