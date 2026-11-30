"""Run the same public-API smoke test against an archive or crates.io."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

mode = sys.argv[1]
assert mode in {"path", "registry"}
dependency = '"=0.0.1"'
if mode == "path":
    dependency = '{ version = "=0.0.1", path = ' + json.dumps(str(Path(sys.argv[2]).resolve())) + ' }'

with tempfile.TemporaryDirectory(prefix="effortless-consumer-", dir=os.environ.get("RUNNER_TEMP")) as temporary:
    root = Path(temporary)
    (root / "src").mkdir()
    (root / "Cargo.toml").write_text(
        '[package]\nname = "effortless-external-consumer"\nversion = "0.0.0"\nedition = "2024"\n'
        '[workspace]\n[dependencies]\n'
        f'effortless-lsp = {dependency}\nserde_json = "1.0.150"\n'
    )
    (root / "src/main.rs").write_text('''use effortless_lsp::{JsonRpcError, JsonRpcId};
use serde_json::json;
use std::collections::HashSet;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let integer: JsonRpcId = serde_json::from_str("1")?;
    let string: JsonRpcId = serde_json::from_str("\\\"1\\\"")?;
    assert_eq!(HashSet::from([integer.clone(), string.clone()]).len(), 2);
    assert_eq!(serde_json::to_value(integer)?, json!(1));
    assert_eq!(serde_json::to_value(string)?, json!("1"));
    assert!(serde_json::from_str::<JsonRpcId>("null").is_err());
    let error = JsonRpcError::new(-32600, "Invalid Request");
    let standard: &dyn std::error::Error = &error;
    assert_eq!(standard.to_string(), "-32600: Invalid Request");
    assert_eq!(serde_json::to_value(error)?, json!({"code": -32600, "message": "Invalid Request", "data": null}));
    let detailed = JsonRpcError::with_data(-32603, "Internal error", json!({"detail": "frame"}));
    assert_eq!(detailed.data, Some(json!({"detail": "frame"})));
    Ok(())
}
''')
    environment = dict(os.environ, CARGO_TARGET_DIR=str(root / "target"))
    subprocess.run(["cargo", "generate-lockfile"], cwd=root, env=environment, check=True)
    metadata = json.loads(subprocess.check_output(
        ["cargo", "metadata", "--locked", "--format-version", "1"], cwd=root, env=environment
    ))
    package = next(p for p in metadata["packages"] if p["name"] == "effortless-lsp")
    assert package["version"] == "0.0.1"
    if mode == "registry":
        assert package["source"] == "registry+https://github.com/rust-lang/crates.io-index"
    else:
        assert Path(package["manifest_path"]).parent == Path(sys.argv[2]).resolve()
    subprocess.run(["cargo", "run", "--locked"], cwd=root, env=environment, check=True)
print(f"Outside consumer passed using {mode} dependency.")
