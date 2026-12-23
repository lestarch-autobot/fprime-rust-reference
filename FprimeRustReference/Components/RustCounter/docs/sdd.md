# FprimeRustReference::RustCounter

## Introduction

`RustCounter` is an active component implemented in Rust through `fprime-rust`. It keeps a counter
that commands reset and bump, saturating at a parameter; a rate-group port counts ticks; every command
completion is reported on an output port to a C++ component. It exists to exercise the Rust integration
end to end in the reference deployment.

## Requirements

| ID | Requirement | Verification |
|---|---|---|
| REQ-RustCounter-001 | RESET shall set the counter to zero and emit `ResetIssued`. | Unit Test; Integration Test: IT-2, IT-4 |
| REQ-RustCounter-002 | A BUMP within THRESHOLD shall add its amount to the counter and emit `Bumped` with the new value. | Unit Test; Integration Test: IT-2, IT-4 |
| REQ-RustCounter-003 | A BUMP past THRESHOLD shall set the counter to THRESHOLD and emit `Saturated`, never wrapping. | Unit Test; Integration Test: IT-3 |
| REQ-RustCounter-004 | Every RESET or BUMP shall publish `Counter` and send it on `countOut`, changed or not. | Unit Test; Integration Test: IT-2, IT-4 |
| REQ-RustCounter-005 | Each `tick` shall increment `TickCount` and publish `TickCount` and `Counter`. | Unit Test; Integration Test: IT-1 |
| REQ-RustCounter-006 | A THRESHOLD update shall take effect on the next BUMP. | Unit Test; Integration Test: IT-3 |
| REQ-RustCounter-007 | RustCounter shall publish `ThresholdValid`, the validity of THRESHOLD as read by its handler, with every `Counter` sample (RESET, BUMP and tick). | Unit Test |
| REQ-RustCounter-008 | PANIC shall raise an F Prime assertion at its source line in `RustCounter.rs`, which the deployment reports as a FATAL event. Only the component's thread shall stop. | Unit Test; Integration Test: IT-9, IT-10 |

Command table (REQ-RustCounter-001..003, 008): `RESET`, `BUMP(amount: U32, 0..=4294967295)`, `PANIC`. Event table:
`ResetIssued`, `Bumped(value)`, `Saturated(value, threshold)`. Telemetry table: `Counter`, `TickCount`, `ThresholdValid`.
Parameter table: `THRESHOLD` (U32, 0..=4294967295, default 100; 0 pins the counter at 0). `THRESHOLD_PRM_SET/SAVE`
and persistence in `PrmDb.dat` are owned by the autocoded parameter base and `Svc.PrmDb`.

## Design

```
                    +---------------------+
 tick : Svc.Sched ->|                     |-> countOut : FprimeRustReference.Count
                    |     RustCounter     |
                    |      (active)       |
                    +---------------------+
   special ports: time get, command reg/recv/resp, event, text event, telemetry, param get/set
```

| Port | Kind | Type | Purpose |
|---|---|---|---|
| tick | async input | Svc.Sched | rate-group tick, counts ticks |
| countOut | output | FprimeRustReference.Count | report counter after each command |

| Command | Args | Effect |
|---|---|---|
| RESET | — | counter = 0; `ResetIssued`; `Counter`; `countOut` |
| BUMP | amount: U32 | if counter + amount > THRESHOLD (computed with `saturating_add`): counter = THRESHOLD, `Saturated(counter, THRESHOLD)`; else counter += amount, `Bumped(counter)` (amount 0 and the equality case are `Bumped`); then `Counter`; `countOut` |
| PANIC | — | panics: an F Prime assertion, then a FATAL event. The component does not handle another message, and `Svc.FatalHandler` ends the flight software |

| Event | Severity | Args |
|---|---|---|
| ResetIssued | activity low | — |
| Bumped | activity low | value: U32 |
| Saturated | warning low | value: U32, threshold: U32 |

| Telemetry | Type | When |
|---|---|---|
| Counter | U32 | every RESET/BUMP and every tick |
| TickCount | U32 | every tick (wraps at U32::MAX) |
| ThresholdValid | Fw.ParamValid | with every `Counter` sample: DEFAULT until THRESHOLD is set, VALID after `THRESHOLD_PRM_SET` (id 2) |

| Parameter | Type | Default |
|---|---|---|
| THRESHOLD | U32 | 100 |

### Configure

Instance: active, queue `Default.QUEUE_SIZE`, stack `Default.STACK_SIZE`, priority 18; `tick` driven by
rate group 1 (1 Hz: `Main.cpp` `startRateGroups(Fw::TimeInterval(1, 0))`, divider 1 in
`ReferenceDeploymentTopology.cpp`). Source files: `RustCounter.fpp`, `RustCounter.rs` only.

### Behavior

At construction counter = 0 and tick count = 0; nothing is published until the first handler call. BUMP
reads THRESHOLD (`paramGet_THRESHOLD`; the FPP default applies when prmDb has no value and the validity is
published as `ThresholdValid` with every report, REQ-RustCounter-007),
computes `counter.saturating_add(amount)`, and chooses `Saturated` (clamping to THRESHOLD, also when
THRESHOLD was lowered below the current counter) or `Bumped`; RESET clears. Each command completion writes
`Counter` and sends the value on `countOut`; each tick increments `TickCount` and writes `TickCount` and
`Counter`. RESET and BUMP respond `OK`; there is no rejectable input. PANIC never responds. All port and command handlers run on the
component's thread; `parameter_updated` (default no-op) would run on the command caller's thread.

```mermaid
sequenceDiagram
  participant G as cmdDisp
  participant R as rustCounter
  participant L as relay
  G->>R: BUMP(amount)
  R->>R: paramGet THRESHOLD; sum = counter.saturating_add(amount)
  R->>G: Bumped(sum) or Saturated(THRESHOLD, THRESHOLD)
  R->>L: countOut(counter)
  R->>G: cmdResponse OK
```

## Integration tests

Run through the GDS from [`test/int`](../../../../test/int):

| Test | Function | Purpose |
|---|---|---|
| IT-1 | `test_is_streaming` | Rate groups drive the active and the queued Rust component |
| IT-2 | `test_counter_commands` | Commands, events and telemetry of the active Rust component |
| IT-3 | `test_counter_parameter` | A Rust handler reads a parameter set from the ground |
| IT-4 | `test_counts_cross_languages_and_libraries` | A count goes Rust to C++ to Rust to Rust, across two libraries |
| IT-7 | `test_sequence_drives_rust_components` | A WebAssembly sequence on `Svc.WasmSequencer` commands every Rust component |
| IT-9 | `test_panic_is_a_fatal_event` | A panic in a Rust command handler reaches the ground as a FATAL event at its Rust source location |
| IT-10 | `test_panic_only_stops_its_thread` | After a panic the process runs on and the other components respond; only this component does not. Runs against the unit-test build's deployment, whose FATAL handler does nothing |

## Unit-test list

| Test | Description | Requirements |
|---|---|---|
| UT-RC-1 | RESET after BUMP(5): `ResetIssued`, `Counter` 0, `countOut(0)`, response OK | REQ-RustCounter-001, REQ-RustCounter-004 |
| UT-RC-2 | THRESHOLD 10: BUMP(4) → `Bumped(4)`; BUMP(6) → `Bumped(10)` (equality); BUMP(1) → `Saturated(10, 10)`, counter 10; BUMP(0) → `Bumped(10)` | REQ-RustCounter-002, REQ-RustCounter-003 |
| UT-RC-3 | counter 1, BUMP(4294967295) → `Saturated(100, 100)`, no panic | REQ-RustCounter-003 |
| UT-RC-4 | THRESHOLD set to 3 while counter is 5: next BUMP(1) → `Saturated(3, 3)`, counter 3 | REQ-RustCounter-006 |
| UT-RC-5 | three `tick` calls: `TickCount` 1, 2, 3 and `Counter` written each time; no `countOut` | REQ-RustCounter-005 |
| UT-RC-6 | `loadParameters` with no stored value then BUMP: `ThresholdValid` DEFAULT; after PRM_SET THRESHOLD and BUMP: `ThresholdValid` VALID | REQ-RustCounter-007 |
| UT-RC-7 | PANIC ends the process with an assertion at `RustCounter.rs:<line>`, no assert hook registered (death test) | REQ-RustCounter-008 |
