# rust_reference_sequences

Sequences for the reference deployment, written in Rust and compiled to WebAssembly with
[`fprime-wasm`](https://github.com/fprime-community/fprime-wasm). They run on `ReferenceDeployment.wasmSeq`
(`Svc.WasmSequencer`). [`../sequence_integration_test.py`](../sequence_integration_test.py) builds this crate against the
running deployment's dictionary, uplinks the sequences, runs them and checks what the Rust components report. The crate
follows F Prime's `TestDeploymentsProject/Ref/test/int/rust`.

| Sequence | What it does |
|---|---|
| `rust_components` | Commands `rustCounter`, `rustMonitor` and `rollingStats`, reads their telemetry back, and handles a refused command. Exits non-zero on a wrong answer |
| `refused_command` | Sends a command `rustMonitor` refuses, in `Checked` mode, which panics the sequence |

```bash
fprime-wasm build    # target/wasm32v1-none/release/<sequence>.wasm
fprime-wasm test     # tests/, on the ground interpreter with a simulated deployment
fprime-wasm verify   # load each sequence within the limits of sequencer.toml
```

`build.rs` generates the typed command, telemetry and parameter API from the dictionary named by `REFERENCE_DICTIONARY`, or
from the one `fprime-util build` left in `build-artifacts/`. `Cargo.lock` is committed, so builds use fixed crate versions.
`sequencer.toml` holds the limits of `wasmSeq`, which uses the default `Svc::WasmSequencer::Config()`.
