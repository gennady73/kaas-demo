# R3-04 bounded payload runtime

This package prepares one later tenant-path payload check. It does not enable or deploy the client. The original four R2 client Jobs and frozen R2 source remain unchanged.

The [completed scoped qualification](../../docs/r3-04-qualified-2026-12-01.md) records one successful fresh eight-record retest and separate reconciliation of the original pending records. This canonical package remains disabled. Enabled inputs under `qualification/r3/r3-04/` are historical execution evidence with expired anchors, not an active GitOps deployment source. The approved two consumer quotas are 262144 B/s, published and manually synced at f0d4bb7. Publishing this runtime/evidence follow-up does not change that live pin or run workloads.

The exact scope is four existing topics, each with one 1,000-byte control and one 2,097,152-byte value: eight originals and **8,392,608 decimal value bytes**. Keys and Kafka/TLS/replication overhead are additional. This is neither a capacity run nor qualification of the target workload's 10M upper value size. Above-limit rejection stays offline; no oversized request, topic configuration, ACL, quota, group reset, deletion or notification is part of this package.

The native module uses the pinned confluent-kafka-go/librdkafka 2.14.0 build and k6 1.7.1. Existing canonical consumer groups must be inactive and caught up. Four producer handles overlap, with sequential records per handle, to avoid serial waits against the existing per-principal quotas. Application retries are zero; enqueue success is not a delivery acknowledgement. Each ID is admitted once, and uncertain delivery stops without retry. Existing credentials and cluster CA are mounted read-only, never embedded in the image or evidence.

The launcher requires a separate true arming file and a valid explicitly enabled runtime. The published candidate remains suspended, false-armed, with false authorization flags, no authority reference and no start anchor. The image defaults to this disabled state. A live run requires a unique run ID, recomputed plan hash, exact image/source/binary pins, an owner-approved execution reference and a fresh whole-Job time anchor. Do not unsuspend an old Job or reuse a run ID.

Total client scope is at most 300 seconds. The launcher allows at most 285 seconds, with a five-second kill bound and a 295-second anchored limit; the Job active deadline is 295 seconds. Slow scheduling/startup (>45 seconds) fails closed. Generation, assignment, retries (zero), drain, journal fsync and shutdown count toward the budget. No second attempt is automatic.

The client reuses the existing RWO evidence PVC and must be colocated with the existing sink. Its sandbox UID/fsGroup matches the sink so that exclusive 0600 metadata journals can be exported. This is an explicitly trusted owner harness, not a hostile-tenant isolation claim. The added client request is 100m CPU/256Mi memory, limits 1 CPU/1Gi, transient only. The local generator took about 24 seconds with cached values; this does not guarantee sandbox timing. There is no new PVC, broker or sink Deployment.

## Build and offline checks

From this repository's root, use the pinned Go 1.26.4 toolchain and available offline module cache:

```sh
cd tests/r3-data/native
GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off go test -race ./...
GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off go build -o /tmp/r304-k6 ./cmd/k6
cd ../../..
python3 packaging/r3-payload-runtime/prepare_context.py --binary /tmp/r304-k6 --output /tmp/r304-context
node --test tests/r3-data/test-runtime-policy.mjs tests/r3-data/test-session.mjs tests/r3-data/payload/test-adapter.mjs
python3 packaging/r3-payload-runtime/test_runtime.py
python3 packaging/r3-payload-runtime/validate.py
```

`prepare_context.py` creates an exact archive, source manifest, native source hashes, binary pin and disabled runtime. Image compilation is separate from client execution. OpenShift rewrites the submitted Dockerfile; an identical `submitted-build-definition.txt` is preserved and verified along with every runtime artifact. The archive receipt still hashes the exact submitted Dockerfile. Do not remove runtime hash checks to accommodate platform metadata.

The image's build step checks the staged binary's SDK identity/API mapping, source hashes, launcher prerequisites and k6 imports without constructing Kafka clients. An image build does not qualify payload delivery. `build.yaml` is build-only and is not included in any automatically synced deployment path.

## Evidence and one later run

A successful runtime produces 32 hash-chained metadata events: eight intent/ACK/raw-receipt/explicit-commit joins, followed by a separate exclusive durable completion record. Values/passwords are never written to the journal. A durable receipt precedes the corresponding offset commit. A completion record alone is not a PASS.

Before any later execution, refresh the four original Job guards, Kafka/topic/user readiness, quota values, credentials/CA references, sink/PVC/UID placement, exact image availability and inactive caught-up groups. Reuse the existing R2 metadata observer to capture initial/final topic log ends and canonical group offsets. Do not reset or seek groups. Stop if another client is active, baseline positions differ, mounted delivery is unavailable, the byte/record/time budget cannot be met, evidence cannot be made durable or any original Job is not suspended.

After one authorized execution, record the actual client Pod imageID, exit status and whole-Job UTC lifecycle, then export `/var/lib/r2/r3data/<run-id>.jsonl` and `<run-id>.completion.json` from the existing sink (the client sees the same PVC under `/evidence`). Use bounded read-only file export, compare the completion export to its stdout bytes/SHA receipt, and run:

```sh
python3 packaging/r3-payload-runtime/audit_run.py --runtime runtime.json --completion completion.json --journal journal.jsonl --observation observation.json
```

The independent Python implementation regenerates expected values/checksums and joins all IDs, acknowledgement offsets, durable receipts, explicit commits, final offsets, digest and lifecycle observations. Its output says evidence matched, not independently authenticated production acceptance. The coordinator must join actual Kubernetes/observer receipts, preserve all outcomes including incomplete runs and return the new client Job to suspended state. Export evidence to the shared workspace and retain the sandbox copy for at least seven days. PVC sharing inherits infrastructure persistence; it is not an additional storage durability test or backup guarantee.

No command in this guide grants live execution authority or authorizes deleting evidence.
