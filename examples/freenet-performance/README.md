# Freenet 1.0: initial simulator diagnostic

2026-12-28. Research example only; not a SparkTest core feature.

## Reproduce

Linux x86_64, Python 3, GNU timeout. Obtain the official v1.0.0 fdev archive and SHA256SUMS.txt from https://github.com/freenet/freenet-core/releases/tag/v1.0.0. Compare the archive SHA256 with the published checksum before extracting, and make fdev executable. Tested archive SHA256: 0e6ab0e18f6cead5db497001f8aad6f51393f63e241cacdf857400ee6659888f. This verifies checksum agreement, not independent signature authentication.

Source commit for v1.0.0: 7907b3fce6199ba730b3f6558a6d8de9dae454c9 (peeled tag). Binary reports fdev 0.3.344. Environment: isolated Linux x86_64 execution sandbox, 9 logical CPUs visible, approximately 9.7 GiB RAM. No public Freenet peer or public-network load test.

Place the binary at bin/fdev or set FDEV to its absolute path. Run:

```bash
FDEV=/absolute/path/to/fdev python3 run_diagnostic.py
```

The runner produces logs and JSON in results/ (override with FREENET_LAB_RESULTS); use a fresh directory for each run. It runs the six configurations sequentially with 90-second per-run timeouts. Its process status and counts are diagnostics, not operation-level success rates. The checked-in matrix.json and diagnostic-raw.log are from actual runs before adding the optional path overrides; equivalent command and workload.

## Findings

First, the upstream 50-peer baseline with 2,000 configured events, 4 gateways, 46 nodes, seed 0xDEADBEEF, 10–50 ms injected delay and a 1.0 success threshold exited 0. It logged 284 subscription errors and 88 NAT traversal errors (372 ERROR lines). This run used RUST_LOG=error and --disable-metrics; the raw log is preserved. These counts are log occurrences, not necessarily distinct failed end-user requests.

A smaller 10-peer smoke test succeeded at process level. Then we ran the following paired diagnostic scenarios sequentially, with 100 configured events, the same seed, 10–50 ms delay, ring HTL 12, 6–20 connection limits, and 0% or 100% success-rate gate.

| Peers | Gate | Exit | Wall seconds | Subscribe errors | NAT errors | Datagram count |
|---:|---:|---:|---:|---:|---:|---:|
|20|0%|0|1.577|11|0|26153|
|20|100%|0|1.405|11|0|26153|
|50|0%|0|4.452|7|7|67259|
|50|100%|0|4.424|7|7|67259|
|100|0%|0|8.275|7|8|116133|
|100|100%|0|8.207|7|8|116133|

The paired event counts are identical at each size. The source at the tested commit parses min_success_rate, print_summary and print_network_stats in TestConfig but the single-process run does not read them or pass them into run_simulation_direct. The same issue is already tracked upstream: https://github.com/freenet/freenet-core/issues/4942. It is not a new discovery. The experiment independently reproduces the symptom on the released binary. The identical log counts do not on their own establish an operation failure fraction.

Source: https://github.com/freenet/freenet-core/blob/7907b3fce6199ba730b3f6558a6d8de9dae454c9/crates/fdev/src/testing/single_process.rs

## Limitations and next step

Wall-clock time is simulator cost, not application latency. Datagram count is fault-injector telemetry since its most recent install; it is not bytes, throughput or unique requests. One seed per configuration, no real-node validation, no per-operation latency or rate measurements. Gateway ratio and default contract count vary with peer count, so this is not a scientifically isolated scale study. Do not extrapolate these figures to real-world networks. A passing process cannot establish its advertised success-rate gate.

Prioritize fixing/instrumenting upstream #4942 and adding a deterministic regression case before larger-scale benchmarks. Then define exactly what counts as an attempted and completed client operation, capture a summary with denominator and latency, validate the gate under deliberately failing workloads, and repeat multiple seeds. A standard SparkTest container example can wrap that validated command later. No product integration or upstream code change is included here.
