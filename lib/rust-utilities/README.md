# rust-utilities

A second F Prime library holding a Rust component. The reference deployment loads it through `library_locations` in
`settings.ini`, the way it would load a third-party library, to show that Rust components from separate libraries share
one Rust archive and one Rust standard library.

| Component | Kind | Purpose |
|---|---|---|
| [`RustUtilities.RollingStats`](RustUtilities/RollingStats/docs/sdd.md) | passive | running statistics of a stream of samples |
