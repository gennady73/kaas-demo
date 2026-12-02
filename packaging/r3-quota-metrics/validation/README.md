# Offline exporter-rule validation

**PASS after correction, upstream1.5.0 offline scope only.** Source under review: f64f088b9f58c3f2ec80e7410568668853561d3c. All deployment/execution gates remain disabled. No sandbox access, remote JMX, HTTP server, Kafka client or live test is needed by this runner.

## Result

| Check group | Result |
|---|---|
| Four explicit users x3quota types x2property orders |24mapping fixtures pass|
| All entities together plus existing health rules |24quota samples +5health samples, no duplicate label sets|
| Scope boundaries |31fixtures exclude other/default/anonymous users, client-ID entities, extra tags, domain and attribute lookalikes|
| Numeric preservation |Zero, NaN, infinity and negative values remain raw; invalid physical values are not accepted as zero|
| Local file baseline/forward/invalid-reload/rollback and counters |7checks, including last-good retention and source containment|
| Total exporter checks |**67pass,0fail**|
| Separate offline configuration guard |**4tests pass**; transport/customizer/server settings are rejected before JVM execution|

The original configuration produced4 genuine failures. All12 quota patterns now use full-input anchors. The exporter internally wraps patterns in `^.*(?:PATTERN).*$`, so an unanchored domain/attribute string is insufficient to enforce the intended boundary. Existing health mappings were preserved exactly. This is a bounded metric-exposure defect, not a Kafka ACL escape or live data incident; f64f088 was never activated.

## Actual execution

`ExporterFixtureRunner.java` loads the real released collector and its SnakeYAML parser from a hash-pinned shaded release jar. It registers synthetic read-only DynamicMBeans in the local JVM platform MBean server and calls the collector directly. It does not attach the Java agent or start its web server. Assertions inspect actual exported family names, labels, types, values and counts, not a reimplementation of Java regex behavior.

Temporary-file checks exercise the collector's own change detection: baseline -> corrected candidate -> intentionally invalid regex -> exact rollback. Health remains available; the invalid file keeps the last good mappings and increments the reload-failure counter. Counter values are read after collection because registry scrape ordering can expose their previous snapshot. This is local exporter behavior, not Kubernetes projection/operator/vendor reload proof.

Comparable original/corrected runs use identical Java harness and fixture hashes. Original failure and final pass records plus raw snapshots are in `../evidence/offline-validation/`. Preliminary harness setup issues (fixture YAML alias limit and counter snapshot ordering) were corrected before those comparable runs; their logs remain in the shared coordinator workspace and are not misreported as candidate defects.

## Dependency and scope

Artifact: official JMX Exporter1.5.0 Java agent jar, used as an offline collector library. SHA256 `0315f3f657876302c6205a98d4036ec775dca529c5d0419ca60ee669c688239f`. Its SHA-512 matches the one pinned in Strimzi0.51.0's Kafka Dockerfile. Installed sandbox version is1.5.0.redhat-00001; that vendor jar was not obtained at the checked public Maven locations and was not executed here. Upstream success must not be labeled vendor-binary validation.

Only the jar locator/hash provenance is included, not the binary. The runner has no download/network code, permits only `lowercaseOutputName` and `rules`, removes injected Java option variables and does not read kubeconfig. Job state is preserved by making no cluster request or write, rather than by claiming a fresh live suspension observation. Containment relies on the configuration guard and inspected local invocation path; OS-level socket tracing was not performed. The selection test/execution flags remain false: this explicit user-authorized offline invocation does not arm any automated or live test path.

## Reproduce offline

Supply the pre-fetched official release jar matching artifact-lock.json and a JDK21+ installation. These commands are local fixture tests, not instructions to run a sandbox workload:

```sh
python3 packaging/r3-quota-metrics/validation/run_offline.py \
  --exporter-jar /path/to/jmx_prometheus_javaagent-1.5.0.jar \
  --java-home /path/to/jdk-21 \
  --out /path/to/new-offline-result-directory

python3 -m unittest discover \
  -s packaging/r3-quota-metrics/validation \
  -p test_offline_safety.py -v
```

A new output directory is required, preserving prior evidence. To reproduce the original defect, pass `--candidate packaging/r3-quota-metrics/evidence/offline-validation/candidate-f64f088.yml`;4of67checks should fail. This negative control was executed before the correction, not rerun after the final successful checks.

## Remaining limits

Actual vendor-patched collector behavior, operator/projection convergence, live series labels/freshness, idle-sensor initialization and separate byte-versus-request enforcement remain for a later approved activation/run. Offline success does not pass R3-05. Publishing the corrected source is also separate; no commit or push occurred here. No automatic workload, additional traffic budget, broker restart, deletion or external notification is enabled.
