# effortless-lsp

Language-neutral JSON-RPC building blocks for language-server tooling. The first
release, `0.0.1`, exposes `JsonRpcId` and `JsonRpcError`; it does not ship a server,
transport, request/response codec, or runtime.

IDs distinguish signed 64-bit integers from strings. Errors serialize with
their numeric code, message, and optional data (JSON null if absent).

```rust
use effortless_lsp::{JsonRpcError, JsonRpcId};

let id = JsonRpcId::Integer(42);
assert_eq!(id.to_string(), "42");
let error = JsonRpcError::new(-32600, "Invalid Request");
assert_eq!(error.code, -32600);
```

Rust baseline: 1.100. Licensed under MIT or Apache-2.0, at your option.

## Development and publication

`cargo test --locked` runs the public contract tests. GitHub Actions additionally
checks formatting and linting, builds the actual package, and tests its archived
contents and an isolated consumer. See [RELEASING.md](https://github.com/EffortlessMetrics/effortless-lsp/blob/main/RELEASING.md) for the
credential-free rehearsal and first-publication procedure.
