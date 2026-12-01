# Disabled R3-05 diagnostic package

See `../../docs/r3-05-bounded-result-2026-12-01.md` for the executed result and limits. Canonical runtime/plan configuration is disabled; do not apply or arm it automatically. The executed source is identified by content hashes in the run capsule, not by a new image build.

Offline checks from repository root:

```sh
node --test tests/r3-quota/test-core.mjs
python3 tests/r3-quota/profile-check.py
(cd packaging/r3-quota && python3 -m unittest -v test_audit test_capsule)
python3 packaging/r3-quota/audit.py qualification/r3/r3-05/run-2026-12-01
```

The final command audits saved evidence only. Exit zero means evidence was processed: inspect `status`, which is currently `INCONCLUSIVE_SCOPED_QUOTA_DIAGNOSTIC`. Do not equate process success with qualification PASS. No offline command contacts Kafka.
