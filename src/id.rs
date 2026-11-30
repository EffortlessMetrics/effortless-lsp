use serde::{Deserialize, Deserializer, Serialize};
use serde_json::Value;

/// JSON-RPC request/response id.
#[derive(Debug, Clone, PartialEq, Eq, Hash, Serialize)]
#[serde(untagged)]
#[non_exhaustive]
pub enum JsonRpcId {
    /// Numeric JSON-RPC id.
    Integer(i64),
    /// String JSON-RPC id.
    String(String),
}

impl JsonRpcId {
    /// Convert a raw JSON value into a valid JSON-RPC id.
    pub fn from_value(value: &Value) -> Option<Self> {
        match value {
            Value::Number(number) => number.as_i64().map(Self::Integer),
            Value::String(value) => Some(Self::String(value.clone())),
            _ => None,
        }
    }

    /// Alias for `from_value` retained for migration ergonomics.
    pub fn try_from_value(value: &Value) -> Option<Self> {
        Self::from_value(value)
    }

    /// Convert this id back into a JSON value for legacy internals.
    pub fn to_value(&self) -> Value {
        match self {
            Self::Integer(value) => Value::Number((*value).into()),
            Self::String(value) => Value::String(value.clone()),
        }
    }
}

impl std::fmt::Display for JsonRpcId {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Self::Integer(raw) => write!(f, "{raw}"),
            Self::String(raw) => write!(f, "{raw}"),
        }
    }
}

impl<'de> Deserialize<'de> for JsonRpcId {
    fn deserialize<D>(deserializer: D) -> Result<Self, D::Error>
    where
        D: Deserializer<'de>,
    {
        let value = Value::deserialize(deserializer)?;
        match value {
            Value::Number(number) => number
                .as_i64()
                .map(JsonRpcId::Integer)
                .ok_or_else(|| serde::de::Error::custom("JSON-RPC id must be an integer")),
            Value::String(value) => Ok(JsonRpcId::String(value)),
            _ => Err(serde::de::Error::custom(
                "JSON-RPC id must be an integer or string",
            )),
        }
    }
}
