//! Public wire and typed-key contract.

use effortless_lsp::{JsonRpcError, JsonRpcId};
use serde_json::{Value, json};
use std::collections::HashSet;

#[test]
fn integer_and_string_ids_keep_their_distinct_wire_and_key_semantics()
-> Result<(), serde_json::Error> {
    let numeric: JsonRpcId = serde_json::from_value(json!(1))?;
    let textual: JsonRpcId = serde_json::from_value(json!("1"))?;
    assert_eq!(numeric.to_string(), textual.to_string());
    assert_eq!(HashSet::from([numeric.clone(), textual.clone()]).len(), 2);
    assert_eq!(numeric.to_value(), json!(1));
    assert_eq!(textual.to_value(), json!("1"));
    assert_eq!(serde_json::to_value(numeric)?, json!(1));
    assert_eq!(serde_json::to_value(textual)?, json!("1"));
    assert_eq!(
        JsonRpcId::from_value(&json!(i64::MIN)),
        Some(JsonRpcId::Integer(i64::MIN))
    );
    assert_eq!(
        JsonRpcId::try_from_value(&json!(i64::MAX)),
        Some(JsonRpcId::Integer(i64::MAX))
    );
    Ok(())
}

#[test]
fn rejects_non_ids_without_coercion() {
    for value in [
        Value::Null,
        json!(1.5),
        json!(true),
        json!({}),
        json!([]),
        json!(u64::MAX),
    ] {
        assert_eq!(JsonRpcId::from_value(&value), None);
        assert_eq!(JsonRpcId::try_from_value(&value), None);
        assert!(serde_json::from_value::<JsonRpcId>(value).is_err());
    }
}

#[test]
fn errors_retain_the_original_shape_and_display() -> Result<(), serde_json::Error> {
    let invalid = JsonRpcError::new(-32600, "Invalid Request");
    let standard: &dyn std::error::Error = &invalid;
    assert_eq!(standard.to_string(), "-32600: Invalid Request");
    assert_eq!(
        serde_json::to_value(invalid)?,
        json!({"code": -32600, "message": "Invalid Request", "data": null})
    );
    let data = json!({"detail": "frame"});
    let with_data = JsonRpcError::with_data(-32603, "Internal error", data.clone());
    assert_eq!(with_data.data, Some(data.clone()));
    assert_eq!(
        serde_json::to_value(with_data)?,
        json!({"code": -32603, "message": "Internal error", "data": data})
    );
    Ok(())
}
