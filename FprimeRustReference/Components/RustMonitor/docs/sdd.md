# FprimeRustReference::RustMonitor

## Introduction

`RustMonitor` is a queued component implemented in Rust through `fprime-rust`. It receives counts
relayed by the C++ `Relay` component, compares them with a commanded limit, and publishes telemetry
when run from a rate group. It exercises the queued kind and its queue dispatch from Rust, a sync and an
async typed input port, a rejectable command, and events of two severities.

## Requirements

| ID | Requirement | Verification |
|---|---|---|
| REQ-RustMonitor-001 | SET_LIMIT with a non-zero limit shall store it, emit `LimitSet` and publish `Limit`. | Unit Test; Integration Test: IT-5 |
| REQ-RustMonitor-002 | SET_LIMIT with limit zero shall respond VALIDATION_ERROR, emit `InvalidLimit` and leave the limit unchanged. | Unit Test; Integration Test: IT-6 |
| REQ-RustMonitor-003 | Each count received shall be published on `LastCount`. | Unit Test; Integration Test: IT-4, IT-5 |
| REQ-RustMonitor-004 | A count greater than the limit shall emit `LimitExceeded` and increment and publish `Exceedances`. | Unit Test; Integration Test: IT-5 |
| REQ-RustMonitor-005 | Each `run` shall deliver every queued count and command to its handler, then increment and publish `RunCount` and publish `Limit`. | Unit Test; Integration Test: IT-1 |
| REQ-RustMonitor-006 | Until SET_LIMIT is accepted, the limit shall be 4294967295. | Unit Test; Integration Test: IT-5, IT-6 |
| REQ-RustMonitor-007 | SET_LIMIT received while the component queue is full shall be answered BUSY by the overflow hook, without assert or silent drop. | Unit Test |
| REQ-RustMonitor-008 | Each count received shall be sent on `sampleOut` when it is connected, and the returned mean published on `MeanCount`. | Unit Test; Integration Test: IT-4 |

Command table: `SET_LIMIT(limit: U32, 1..=4294967295)`. Event table: `LimitSet(limit)`, `InvalidLimit(limit)`,
`LimitExceeded(count, limit)`. Telemetry table: `RunCount`, `LastCount`, `Exceedances`, `Limit`, `MeanCount`.
Constants: initial limit `U32::MAX` = 4294967295 (REQ-RustMonitor-006).

## Design

```
                                    +---------------------+
 run : Svc.Sched ------------------>|                     |
 countIn : FprimeRustReference.Count|     RustMonitor     |
   (async, drop) ------------------>|      (queued)       |--> sampleOut : RustUtilities.Sample
                                    +---------------------+
   special ports: time get, command reg/recv/resp, event, text event, telemetry
```

| Port | Kind | Type | Purpose |
|---|---|---|---|
| run | sync input | Svc.Sched | queue drained by the generated entry; publish RunCount and Limit |
| countIn | async input, `drop` on queue full | FprimeRustReference.Count | count from relay |
| sampleOut | output, optional | RustUtilities.Sample | forward each count; returns the mean of the counts |

| Command | Args | Effect |
|---|---|---|
| SET_LIMIT | limit: U32 | limit > 0: store, `LimitSet`, `Limit`, OK; limit = 0: `InvalidLimit`, VALIDATION_ERROR; queue full: BUSY (overflow hook) |

| Event | Severity | Args |
|---|---|---|
| LimitSet | activity low | limit: U32 |
| InvalidLimit | warning low | limit: U32 |
| LimitExceeded | warning high | count: U32, limit: U32 |

| Telemetry | Type | When |
|---|---|---|
| RunCount | U32 | every run (wraps at U32::MAX) |
| LastCount | U32 | every count |
| Exceedances | U32 | every exceedance (wraps at U32::MAX) |
| Limit | U32 | every run and every SET_LIMIT accepted |
| MeanCount | F64 | every count, when `sampleOut` is connected |

Parameters: none.

### Configure

Instance: queued, queue `Default.QUEUE_SIZE` (10); `run` driven by rate group 1 (1 Hz, see RustCounter
§Configure). A queue-full count is dropped without report (F Prime counts it in `getNumMsgsDropped()` but emits nothing); the
reference accepts a missed comparison because counts arrive only from RustCounter commands and the GDS command
rate stays below the 10-per-run queue depth; a flight monitor would publish `ctx.num_msgs_dropped()` each run or
use `hook` with a dropped-count channel.
`SET_LIMIT` is declared `hook`: on a full queue (10 queued `SET_LIMIT`s plus counts within one 1 Hz run) its overflow hook
answers `BUSY` on the caller's thread — no assert, no silent drop. The deployment raises
`CdhCoreConfig.QueueSizes.cmdDisp` to 20 (`ReferenceDeployment/CdhCoreConfig/`): a drain answers up to 10 commands in one burst,
more than the dispatcher's default 10-deep status queue holds. Source files: `RustMonitor.fpp`,
`RustMonitor.rs` only.

### Behavior

At construction limit = U32::MAX and all counts are 0. Counts and commands queue until `run`: the generated
`run` entry drains the queue (`dispatchAvailableMessages()`, fprime-rust §Behavior) so the queued `countIn` and
`SET_LIMIT` handlers run on the rate-group thread before `run_handler` is entered; all Rust state is therefore
touched on one thread and only one `&mut` is ever live. A dispatched count is
published as `LastCount`; when it exceeds the limit, `LimitExceeded` is emitted and `Exceedances`
incremented and published. The count is then sent on `sampleOut`, if connected, and the returned mean published as
`MeanCount`; the reference connects it to `RustUtilities.RollingStats`, a Rust component in another library. SET_LIMIT validates non-zero before storing. After dispatch `run` increments and
publishes `RunCount` and publishes `Limit`.

```mermaid
sequenceDiagram
  participant RG as rateGroup1
  participant L as relay
  participant M as rustMonitor
  L->>M: countIn(count) (queued)
  RG->>M: run
  M->>M: generated run entry drains queue: countIn → LastCount; if count > limit: LimitExceeded, Exceedances
  M->>M: RunCount += 1; publish RunCount, Limit
```

## Integration tests

Run through the GDS from [`test/int`](../../../../test/int):

| Test | Function | Purpose |
|---|---|---|
| IT-1 | `test_is_streaming` | Rate groups drive the active and the queued Rust component |
| IT-4 | `test_counts_cross_languages_and_libraries` | A count goes Rust to C++ to Rust to Rust, across two libraries |
| IT-5 | `test_monitor_limit` | The queued Rust component reports a count above the commanded limit |
| IT-6 | `test_refused_commands` | A refusal by a Rust handler reaches the ground as a failed command |
| IT-7 | `test_sequence_drives_rust_components` | A WebAssembly sequence on `Svc.WasmSequencer` commands every Rust component |
| IT-8 | `test_failed_sequence_leaves_the_components_running` | A panicking sequence leaves components and interpreter running |

## Unit-test list

| Test | Description | Requirements |
|---|---|---|
| UT-RM-1 | SET_LIMIT(4) then `run`: `LimitSet(4)`, `Limit` 4, response OK | REQ-RustMonitor-001 |
| UT-RM-2 | SET_LIMIT(0) then `run`: `InvalidLimit(0)`, response VALIDATION_ERROR, `Limit` unchanged (4294967295) | REQ-RustMonitor-002, REQ-RustMonitor-006 |
| UT-RM-3 | countIn(3) then `run` with limit 4: `LastCount` 3, no `LimitExceeded`; countIn(10) then `run`: `LimitExceeded(10, 4)`, `Exceedances` 1 | REQ-RustMonitor-003, REQ-RustMonitor-004 |
| UT-RM-4 | two counts queued, one `run`: both handled before `run_handler`, `RunCount` 1, `Limit` published; `run` with an empty queue: `RunCount` 2 | REQ-RustMonitor-005 |
| UT-RM-5 | ten `SET_LIMIT`s queued without dispatch fill the queue; the eleventh is answered BUSY by the overflow hook on the caller's thread, no assert; a following `run` dispatches the ten and the last limit is in effect | REQ-RustMonitor-007, REQ-FprimeRust-032 |
| UT-RM-6 | countIn(6) then `run`: `sampleOut(6)`, `MeanCount` is the value it returned | REQ-RustMonitor-008 |
| UT-RM-7 | with `sampleOut` unconnected a count is handled without assert and without `MeanCount` | REQ-RustMonitor-008 |
