# ReferenceDeployment

Linux deployment of the reference components. Build and run it from the root of the project, as described in the
[project README](../../README.md).

It uses F Prime's core subtopologies: `CdhCore` (command dispatching, events, telemetry, health), `ComCcsds` (CCSDS framing
over TCP), `FileHandling` (file uplink and downlink, parameter database) and `DataProducts`.

| Instance | Component | Notes |
|---|---|---|
| `rustCounter` | `FprimeRustReference.RustCounter` | Rust, active; ticked at 1 Hz |
| `rustMonitor` | `FprimeRustReference.RustMonitor` | Rust, queued; handles its queue at 1 Hz |
| `rollingStats` | `RustUtilities.RollingStats` | Rust, passive; from `lib/rust-utilities` |
| `relay` | `FprimeRustReference.Relay` | C++, passive |
| `wasmSeq` | `Svc.WasmSequencer` | WebAssembly sequences |
| `cmdSeq` | `Svc.CmdSequencer` | binary command sequences |

`CdhCoreConfig` raises the command dispatcher's queue depth to 20: `rustMonitor` answers up to ten queued commands in one
burst. It raises the event manager's to 50: a sequence logs more events at once than the default of 10 holds, and those that
do not fit are dropped. File uplink, downlink and the parameter file are restricted to the directory the flight software runs
in.
