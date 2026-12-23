# F Prime Rust Reference: Implementing Components in Rust

[`fprime-rust`](https://github.com/lestarch-autobot/fprime-rust) provides an autocoder that binds F Prime components to
implementations written in Rust. `fprime-rust-reference` (this repository) is a reference project that builds on it. It has
the shape of [`fprime-python-reference`](https://github.com/fprime-community/fprime-python-reference).

The deployment also ships F Prime's `Svc.WasmSequencer`, whose WebAssembly interpreter is written in Rust, and runs
sequences on it that command the Rust components. Components and interpreter are linked into the executable as one Rust
archive with one Rust standard library.

## Example components

| Component | Kind | Language | Purpose |
|---|---|---|---|
| [`RustCounter`](FprimeRustReference/Components/RustCounter/docs/sdd.md) | active | Rust | counter with commands, events, telemetry and a `THRESHOLD` parameter |
| [`RustMonitor`](FprimeRustReference/Components/RustMonitor/docs/sdd.md) | queued | Rust | compares counts with a commanded limit; answers BUSY on a full queue |
| [`RollingStats`](lib/rust-utilities/RustUtilities/RollingStats/docs/sdd.md) | passive | Rust | statistics of the counts; lives in a second library, `lib/rust-utilities` |
| [`Relay`](FprimeRustReference/Components/Relay/docs/sdd.md) | passive | C++ | forwards counts from `RustCounter` to `RustMonitor` |

```mermaid
flowchart LR
  G[ground or wasmSeq] -- commands --> C[rustCounter, Rust]
  C -- count --> R[relay, C++] -- count --> M[rustMonitor, Rust]
  M -- sample --> S[rollingStats, Rust, lib/rust-utilities]
  S -. mean .-> M
```

## Building

The build needs a [Rust toolchain](https://www.rust-lang.org/tools/install), 1.87 or newer, with `cargo` on the `PATH`. CI
builds this project with 1.100.0; `fprime-rust`'s CI builds its fixture project, `Svc.WasmSequencer` included, with 1.87.0.

Clone the `devel` branch with its submodules, and install `requirements.txt` into a virtual environment:

```bash
git clone --branch devel --recurse-submodules https://github.com/lestarch-autobot/fprime-rust-reference.git
cd fprime-rust-reference
python3 -m venv fprime-venv
. fprime-venv/bin/activate
pip install -r requirements.txt
```

Then build:

```bash
. fprime-venv/bin/activate
fprime-util generate
fprime-util build
```

The first `fprime-util build` downloads the `spacewasm` crates from crates.io. F Prime builds all Rust code of the deployment
into one static archive, as [Rust Code in F Prime Executables](https://github.com/lestarch-autobot/fprime/blob/rust-archive/docs/user-manual/build-system/rust.md)
describes.

> [!NOTE]
> `lib/fprime` is the branch `rust-archive` of [`lestarch-autobot/fprime`](https://github.com/lestarch-autobot/fprime/tree/rust-archive),
> which adds this to F Prime. It returns to `nasa/fprime` once F Prime has it.

## Running

From the root of the project, start the GDS, which also starts the flight software:

```bash
. fprime-venv/bin/activate
fprime-gds --app build-artifacts/*/FprimeRustReference_ReferenceDeployment/bin/FprimeRustReference_ReferenceDeployment
```

> [!NOTE]
> The flight software runs in the directory of its executable, so uplinked files and `PrmDb.dat` are stored there. Without
> `--app`, `fprime-gds` looks for the only file in that directory and stops with `Multiple app candidates` once there are more.

Send `ReferenceDeployment.rustCounter.BUMP` from the *Commanding* tab, then watch `Counter`, `LastCount` and `Mean` under
*Channels* and the components' events under *Events*.

`ReferenceDeployment.rustCounter.PANIC` makes the Rust component panic. The panic is an F Prime assertion: the FATAL event
`AF_ASSERT_0` names the line in `RustCounter.rs`, and `Svc.FatalHandler` ends the flight software one second later. Start the
GDS again to go on.

## Sequences

[`test/int/sequences`](test/int/sequences/README.md) holds sequences written in Rust, compiled to WebAssembly against the
deployment's dictionary. They need the `wasm32v1-none` target and
[`fprime-wasm`](https://github.com/fprime-community/fprime-wasm):

```bash
rustup target add wasm32v1-none
cargo install --locked fprime-wasm@0.2.0-rc.8
(cd test/int/sequences && fprime-wasm build)
```

To run one by hand, uplink `test/int/sequences/target/wasm32v1-none/release/rust_components.wasm` from the *Uplink* tab. The
destination there is a folder: enter `.`, the directory the flight software runs in. The event `FileReceived` names
`./rust_components.wasm`. Then send this command from the *Commanding* tab:

```
ReferenceDeployment.wasmSeq.RUN, "rust_components.wasm", BLOCK
```

## Testing

Unit tests of every component, Rust and C++:

```bash
fprime-util generate --ut
fprime-util check --all
```

F Prime builds the deployment for the unit tests too. This project keeps that build in the unit-test build cache, so
`build-artifacts/` always holds the deployment of `fprime-util build`.

Sequences on the ground, against a simulated deployment (after `fprime-util build`):

```bash
(cd test/int/sequences && fprime-wasm test && fprime-wasm verify)
```

Integration tests run against a live GDS and flight software. After `fprime-util build`, start both in one terminal:

```bash
. fprime-venv/bin/activate
fprime-gds --gui none --app build-artifacts/*/FprimeRustReference_ReferenceDeployment/bin/FprimeRustReference_ReferenceDeployment
```

and run the tests in a second one. They build the sequences themselves, so `fprime-wasm` must be installed (see
[Sequences](#sequences)):

```bash
. fprime-venv/bin/activate
pytest test/int --dictionary build-artifacts/*/FprimeRustReference_ReferenceDeployment/dict/ReferenceDeploymentTopologyDictionary.json
```

| Test | Function | Purpose |
|---|---|---|
| IT-1 | `test_is_streaming` | Rate groups drive the active and the queued Rust component |
| IT-2 | `test_counter_commands` | Commands, events and telemetry of the active Rust component |
| IT-3 | `test_counter_parameter` | A Rust handler reads a parameter set from the ground |
| IT-4 | `test_counts_cross_languages_and_libraries` | A count goes Rust to C++ to Rust to Rust, across two libraries |
| IT-5 | `test_monitor_limit` | The queued Rust component reports a count above the commanded limit |
| IT-6 | `test_refused_commands` | A refusal by a Rust handler reaches the ground as a failed command |
| IT-7 | `test_sequence_drives_rust_components` | A sequence on `wasmSeq` commands every Rust component and checks their telemetry |
| IT-8 | `test_failed_sequence_leaves_the_components_running` | A panicking sequence leaves components and interpreter running |
| IT-9 | `test_panic_is_a_fatal_event` | A panic in a Rust command handler reaches the ground as a FATAL event at its Rust source location |

IT-9 runs last because it ends the flight software. Start the GDS again before the next run.

With `Svc.FatalHandler`, IT-9 cannot show what the panic itself does to the process. In the unit-test build the deployment has
a FATAL handler that does nothing (`ReferenceDeployment/CdhCoreConfig/test`), and one more test runs against it. After
`fprime-util generate --ut` and `fprime-util check --all`, start this deployment instead:

```bash
DEPLOYMENT=$(echo build-fprime-automatic-native-ut/build-artifacts/*/FprimeRustReference_ReferenceDeployment)
fprime-gds --gui none --deployment $DEPLOYMENT --app $DEPLOYMENT/bin/FprimeRustReference_ReferenceDeployment
```

and in the second terminal:

```bash
DEPLOYMENT=$(echo build-fprime-automatic-native-ut/build-artifacts/*/FprimeRustReference_ReferenceDeployment)
pytest test/int/test_build --dictionary $DEPLOYMENT/dict/ReferenceDeploymentTopologyDictionary.json
```

| Test | Function | Purpose |
|---|---|---|
| IT-10 | `test_panic_only_stops_its_thread` | After a panic the process runs on and the other components respond; only the panicked component does not |

The panicked component's queue fills up, so its callers raise more FATAL events later. Start the GDS again before the next run.

CI runs all of these on every pull request ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)). Started by hand
(*Run workflow*), it tests this project with any F Prime repository and revision in place of `lib/fprime`; it has to have
`register_fprime_rust_crate`. The default is the tip of `rust-archive` in `lestarch-autobot/fprime`.

## Layout

```
FprimeRustReference/Components/        project components
FprimeRustReference/Ports/             project port types
FprimeRustReference/ReferenceDeployment/  topology, configuration and Main.cpp
lib/fprime/                            submodule: lestarch-autobot/fprime, branch rust-archive
lib/fprime-rust/                       submodule: lestarch-autobot/fprime-rust
lib/rust-utilities/                    second F Prime library with a Rust component
test/int/                              integration tests
test/int/test_build/                   integration test of the unit-test build's deployment
test/int/sequences/                    sequences run by the integration tests
```

A Rust component is its FPP model annotated `@ fprime-rust`, an implementation `<Component>.rs` next to it, a
`CMakeLists.txt` and, as for any component, unit tests and an SDD. The C++ shim is generated.

## License

Apache 2.0, same as F Prime and `fprime-rust`.
