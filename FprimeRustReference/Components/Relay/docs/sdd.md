# FprimeRustReference::Relay

## Introduction

`Relay` is a passive C++ component that forwards counts from `RustCounter` to `RustMonitor` and
counts what it relayed. It is the C++ endpoint that proves Rust-to-C++ and C++-to-Rust typed ports.

## Requirements

| ID | Requirement | Verification |
|---|---|---|
| REQ-Relay-001 | Each count received on `countIn` shall be sent unchanged on `countOut` when it is connected. | Unit Test; Integration Test: IT-4 |
| REQ-Relay-002 | Each relayed count shall increment and publish `Relayed`. | Unit Test; Integration Test: IT-4 |

Telemetry table: `Relayed` (U32, wraps at U32::MAX).

## Design

```
                                        +-------------+
 countIn : FprimeRustReference.Count -->|    Relay    |--> countOut : FprimeRustReference.Count
                                        |  (passive)  |
                                        +-------------+
   special ports: time get, telemetry
```

| Port | Kind | Type | Purpose |
|---|---|---|---|
| countIn | sync input | FprimeRustReference.Count | count from RustCounter |
| countOut | output | FprimeRustReference.Count | count to RustMonitor |

Commands, events, parameters: none. Telemetry: `Relayed` (U32), written on every count.

### Configure

Instance: passive, base id 0x10026000. No constants.

### Behavior

`countIn_handler` forwards the count on `countOut` when `isConnected_countOut_OutputPort()` is true (an
unguarded call on an unconnected output port asserts), increments `Relayed` and writes it.
It runs on the caller's thread (rustCounter's); `countOut` is wired to an async port, so the Relay never
blocks on the monitor.

```mermaid
sequenceDiagram
  participant C as rustCounter
  participant R as relay
  participant M as rustMonitor
  C->>R: countIn(count)
  R->>M: countOut(count)
  R->>R: Relayed += 1, tlmWrite
```

## Integration tests

Run through the GDS from [`test/int`](../../../../test/int):

| Test | Function | Purpose |
|---|---|---|
| IT-4 | `test_counts_cross_languages_and_libraries` | A count goes Rust to C++ to Rust to Rust, across two libraries |
| IT-7 | `test_sequence_drives_rust_components` | A WebAssembly sequence on `Svc.WasmSequencer` commands every Rust component |

## Unit-test list

| Test | Description | Requirements |
|---|---|---|
| UT-Relay-1 | one countIn(7) invocation produces one countOut(7) | REQ-Relay-001 |
| UT-Relay-2 | three invocations publish Relayed = 1, 2, 3; with countOut unconnected the count is dropped and Relayed still increments | REQ-Relay-002 |
