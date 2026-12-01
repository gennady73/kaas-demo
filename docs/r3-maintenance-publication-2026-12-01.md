# Offline R3 publication and read-only login — December 1, 2026

The owner authorized publication of the [offline preparation](r3-maintenance-offline-2026-12-01.md), candidate source, regression tests, saved validation and documentation. The owning commit includes that scope; prior “local/uncommitted” labels in sealed preparation receipts describe acquisition time. Original sealed evidence and42source fingerprints are unchanged. No test suite was rerun for publication; saved50local checks,4draft-record checks and compile/import evidence were hash-verified.

A new token was used only in a one-shot memory-only CLI session. CA-verified identity is admin. [Read-only receipt](../qualification/r3/maintenance-offline-publication-2026-12-01/readiness.json) confirms all four existing client Jobs suspended/active0 with exact UID/resourceVersions unchanged across two snapshots. Credentials were not persisted and the memfd session is closed. This establishes API authentication and Job state, not all-service health after maintenance.

Deployment/workload/deletion/automatic-sync flags remain false; no manifest registration, sync, image build, workload, live test, notification or Kafka data. The native candidate remains disabled; quota concurrent runtime/criterion, inherited recovery inputs and all six runtime qualification areas remain open. Binary/context archives stay outside Git. Unrelated local Gravitino/deployment-history overlays are excluded. Seven-day shared evidence custody retained.

Publication formatting check: two sealed raw promtool stdout files retain tool-generated blank lines at EOF. Their exact fingerprints are preserved; the whitespace check passes with only the blank-at-EOF rule excluded. No source formatting error was waived.
