# Offline development record

No cluster or Kafka client run occurred. Initial pure worker/controller checks passed before subsequent safety refinements. Adding an exact20-minute approval limit exposed a synthetic fixture constructed with two separate floating-point wall-clock reads, making its nominal1200-second window microscopically too long; six dependent cases stopped at the new guard. The fixture now uses explicit slack and final checks pass. The production limit was not relaxed.

The first real-binary `k6 inspect` attempt failed during local file setup because inspect omits system environment variables by default. An explicit `-e R307_ROOT=<temporary-source-root>` corrected that invocation. Initial stdout/stderr are retained. The successful inspection used an empty local k6 configuration and the verified80f9bc5e binary; it imported/checked the native ABI and two scenarios without starting native Kafka clients. `k6 run` was never invoked.

Offline models simulate control-plane and broker responses. Their synthetic successful cases are regression expectations, not an executed sandbox recovery or a supplier persistence guarantee. Final receipts identify the exact current source hashes and validation commands.

Final primary-source review found that the pinned native Position() helper polls and rejects when a backlog record arrives. The recovery phase intentionally has a backlog, so it now validates the first returned record offset/checksum through Consume(), with no Position() pre-poll. A dedicated regression makes Position() throw if called. Baseline guards also reserve safe-integer range for the full17-record span. These corrections were completed offline before any live attempt.
