use serde::Serialize;
use serde_json::Value;

/// JSON-RPC 2.0 error object
///
/// Represents an error that occurred during request processing.
///
/// This wire type owns protocol facts only. Application-specific classification
/// belongs to the caller, where the originating failure is known.
#[derive(Debug, Serialize, Clone)]
pub struct JsonRpcError {
    /// JSON-RPC error code.
    pub code: i32,

    /// Human-readable error message
    pub message: String,

    /// Additional error data (optional)
    pub data: Option<Value>,
}

impl JsonRpcError {
    /// Create a new error
    pub fn new(code: i32, message: impl Into<String>) -> Self {
        Self {
            code,
            message: message.into(),
            data: None,
        }
    }

    /// Create an error with additional data
    pub fn with_data(code: i32, message: impl Into<String>, data: Value) -> Self {
        Self {
            code,
            message: message.into(),
            data: Some(data),
        }
    }
}

impl std::fmt::Display for JsonRpcError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{}: {}", self.code, self.message)
    }
}

impl std::error::Error for JsonRpcError {}
