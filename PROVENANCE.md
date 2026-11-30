# Initial source extraction

The JSON-RPC ID and error definitions and their implementations were extracted
from [perl-lsp-swarm commit da02a99](https://github.com/EffortlessMetrics/perl-lsp-swarm/blob/da02a99ba8eb3c5eedebadc9ab14bf49e6be0070/crates/perl-lsp-rs-core/src/protocol/jsonrpc.rs).
Source blob: `b03dfdb191701e5d5acb17cb5fd0a796e6cb9d2a`. The original
[commit history](https://github.com/EffortlessMetrics/perl-lsp-swarm/commits/da02a99ba8eb3c5eedebadc9ab14bf49e6be0070/crates/perl-lsp-rs-core/src/protocol/jsonrpc.rs)
retains the original authorship. Preserve the source repository and licenses.
The code changes here are a split into private modules and standalone public
re-exports; source-specific error documentation was generalized without changing
fields, trait implementations, conversions, or serialization.

This is a bounded primitive seed. Request/response types, optional-ID decoding,
application error policy, wire transport, and editor/runtime integrations are not
part of the extraction. No unrelated repository history is imported.
