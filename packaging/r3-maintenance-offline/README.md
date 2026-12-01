# Disabled R3 maintenance preparation

Offline only. No active Kustomize root references this package. No Job, registration, broker change, deletion, external receiver or execution authorization is supplied. The four existing R2 client Jobs remain untouched; last saved state is suspended and cannot be freshly asserted during maintenance.

See [completed work and remaining live/owner joins](../../docs/r3-maintenance-offline-2026-12-01.md). The payload candidate is separate from successful R2. Quota timing/classification is prepared, but a paced concurrent runtime binding must follow the accepted actor/criterion contract; the synchronous payload driver is not quota qualification.

- `monitoring/`: recording-only PrometheusRule candidates and local expression fixtures; evidence-platform candidate held until its actual evaluation plane is verified. No alert entries or routes.
- `payload.disabled.json`: eight controls/boundaries,8,392,608 original-value bytes, values up to2MiB.
- `quota.disabled.json`: proposed3,563-record/3,563,000-byte diagnostic schedule, including Bthrough consumer contention; fairness criterion remains proposed.
- `recovery.disabled.json` and `recovery-records/`: no fault commands; accepted no-loss/3h/6h contract, missing inherited evidence/variant fields left open.
- `continuity-selection.disabled.json`: exact prior24h100MB plan hash; re-entry selection, not an armed plan or24hresult.
- `prepare_image_context.py`: validates a supplied compiled binary hash and creates/reopens a deterministic local tar. Never builds,pushes,deploys or runs it. Pinned inherited base; default entry point always refuses execution.

Reproduce local checks, using available cached tool binaries and a new output directory:

```sh
python3 packaging/r3-maintenance-offline/validate_offline.py \
  --go /path/to/go1.26.4/bin/go --promtool /path/to/promtool-3.7.3 \
  --output /tmp/kaas-r3-offline-validation-new
```

This runs local tests, compiler/import inspection and rule evaluations only. Go dependencies are offline. It does not invoke `oc`, `kubectl`, containers or network/Kafka clients. Four DRAFT recovery consistency checks may be OPEN with exit0; they do not qualify recovery. The candidate executable and image tar stay outside Git. The new64MiB-bounded evidence journal is separate from either existing sink database; actual PVC permission/attachment and power durability remain untested.
