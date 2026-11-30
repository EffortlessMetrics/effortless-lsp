//! Language-neutral JSON-RPC primitives for language-server tooling.
//!
//! This initial release provides identifiers and errors. It is not a complete
//! JSON-RPC envelope model, transport, language server, or LSP framework.
//!
//! ```
//! use effortless_lsp::{JsonRpcError, JsonRpcId};
//!
//! let id = JsonRpcId::Integer(42);
//! assert_eq!(id.to_string(), "42");
//! let error = JsonRpcError::new(-32600, "Invalid Request");
//! assert_eq!(error.code, -32600);
//! ```

mod error;
mod id;

pub use error::JsonRpcError;
pub use id::JsonRpcId;
