"""Inspect the exact Cargo archive before testing it outside the checkout."""

import json
from pathlib import Path, PurePosixPath
import sys
import tarfile
import tomllib

archive, destination, source_sha = sys.argv[1:]
prefix = "effortless-lsp-0.0.1"
required = {
    "Cargo.toml", "Cargo.toml.orig", "Cargo.lock", ".cargo_vcs_info.json",
    "README.md", "PROVENANCE.md", "LICENSE-MIT", "LICENSE-APACHE",
    "src/lib.rs", "src/id.rs", "src/error.rs", "tests/primitives.rs",
}
with tarfile.open(archive) as package:
    members = package.getmembers()
    for member in members:
        path = PurePosixPath(member.name)
        assert path.parts[0] == prefix and ".." not in path.parts, member.name
        assert member.isfile(), member.name
    names = {str(PurePosixPath(member.name).relative_to(prefix)) for member in members}
    assert required <= names, required - names
    manifest = tomllib.loads(package.extractfile(f"{prefix}/Cargo.toml").read().decode())
    assert manifest["package"]["name"] == "effortless-lsp"
    assert manifest["package"]["version"] == "0.0.1"
    assert manifest["package"]["license"] == "MIT OR Apache-2.0"
    assert manifest["package"]["rust-version"] == "1.100"
    for section in ("dependencies", "dev-dependencies", "build-dependencies"):
        for dependency in manifest.get(section, {}).values():
            assert not isinstance(dependency, dict) or not {"path", "git", "registry"} & dependency.keys()
    vcs = json.load(package.extractfile(f"{prefix}/.cargo_vcs_info.json"))
    assert vcs["git"]["sha1"] == source_sha
    assert not vcs["git"].get("dirty", False)
    package.extractall(Path(destination), filter="data")
print("Archive identity, provenance, licenses, registry dependencies, and test files verified.")
