# RustUtilities::RollingStats

## Introduction

`RollingStats` is a passive component implemented in Rust through `fprime-rust`. It keeps the count, minimum, maximum and
mean of the samples it receives and answers each sample with the mean so far. It lives in the `rust-utilities` library, not
in the project, so the reference deployment shows Rust components from two libraries sharing one Rust standard library.

## Requirements

| ID | Requirement | Verification |
|---|---|---|
| REQ-RollingStats-001 | Each sample shall update the count, minimum, maximum and mean, publish them, and be answered with the mean. | Unit Test; Integration Test: IT-4 |
| REQ-RollingStats-002 | REPORT shall emit `Report` with the statistics and leave them unchanged. | Unit Test; Integration Test: IT-4, IT-7 |
| REQ-RollingStats-003 | REPORT without samples shall emit `NoSamples` and respond EXECUTION_ERROR. | Unit Test; Integration Test: IT-6 |
| REQ-RollingStats-004 | RESET shall forget every sample, publish the empty statistics and emit `StatsReset` with the number of samples discarded. | Unit Test; Integration Test: IT-7 |

## Design

```
                                        +----------------------+
 sampleIn : RustUtilities.Sample -> F64 |     RollingStats     |
   (guarded) -------------------------->|      (passive)       |
                                        +----------------------+
   special ports: time get, command reg/recv/resp, event, text event, telemetry
```

| Port | Kind | Type | Purpose |
|---|---|---|---|
| sampleIn | guarded input | RustUtilities.Sample | receive a sample, return the mean |

| Command | Kind | Effect |
|---|---|---|
| REPORT | guarded | `Report`, OK; without samples `NoSamples`, EXECUTION_ERROR |
| RESET | guarded | statistics cleared and published, `StatsReset`, OK |

| Event | Severity | Args |
|---|---|---|
| Report | activity high | samples: U32, minimum: U32, maximum: U32, mean: F64 |
| NoSamples | warning low | none |
| StatsReset | activity low | discarded: U32 |

| Telemetry | Type | When |
|---|---|---|
| SampleCount | U32 | every sample and RESET |
| Minimum | U32 | every sample and RESET (0 when empty) |
| Maximum | U32 | every sample and RESET (0 when empty) |
| Mean | F64 | every sample and RESET (0 when empty) |

Parameters: none.

### Behavior

The mean is updated incrementally (`mean += (sample - mean) / count`), so memory does not grow with the number of samples.
The count stops at 4294967295; from there on the mean is a moving average over that many samples. Handlers run on the
caller's thread, one at a time: samples arrive on the thread of the component that sends them, commands on the command
dispatcher's thread.

## Integration tests

Run through the GDS from the reference deployment's [`test/int`](../../../../../test/int): IT-4
(`test_counts_cross_languages_and_libraries`), IT-6 (`test_refused_commands`) and IT-7
(`test_sequence_drives_rust_components`).

## Unit-test list

| Test | Description | Requirements |
|---|---|---|
| UT-RS-1 | 100 random samples: every answer and channel matches statistics computed by the test | REQ-RollingStats-001 |
| UT-RS-2 | samples 4294967295 and 0 | REQ-RollingStats-001 |
| UT-RS-3 | REPORT twice after samples 2 and 4: `Report(2, 2, 4, 3.0)` twice | REQ-RollingStats-002 |
| UT-RS-4 | REPORT without samples: `NoSamples`, EXECUTION_ERROR | REQ-RollingStats-003 |
| UT-RS-5 | RESET after a sample: `StatsReset(1)`, zeroes published; the next sample sets a new minimum | REQ-RollingStats-004 |
