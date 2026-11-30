//! Language-neutral JSON-RPC primitives for language-server tooling.
//!
//! This prerelease provides identifiers and errors. It is not a complete
//! JSON-RPC envelope model, transport, language server, or LSP framework.

mod error;
mod id;

pub use error::JsonRpcError;
pub use id::JsonRpcId;
