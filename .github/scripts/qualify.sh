#!/usr/bin/env bash
set -euo pipefail

test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
test -z "$(git status --porcelain)"
cargo fmt --all -- --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked --all-targets
cargo test --locked --doc
cargo publish --locked --dry-run --package effortless-lsp --registry crates-io
# Modern Cargo treats publish's tarball as intermediate; package retains it.
cargo package --locked --package effortless-lsp

scratch=$(mktemp -d "${RUNNER_TEMP:-/tmp}/effortless-package.XXXXXX")
trap 'rm -rf "$scratch"' EXIT
archive="$PWD/target/package/effortless-lsp-0.0.1.crate"
python3 .github/scripts/check_archive.py "$archive" "$scratch" "$GITHUB_SHA"
(
  cd "$scratch/effortless-lsp-0.0.1"
  export CARGO_TARGET_DIR="$scratch/target"
  cargo test --locked --all-targets
  cargo test --locked --doc
  RUSTDOCFLAGS='-D warnings' cargo doc --locked --no-deps
)
python3 .github/scripts/consumer.py path "$scratch/effortless-lsp-0.0.1"
test -z "$(git status --porcelain)"
mkdir -p target/release-proof
cp "$archive" target/release-proof/
(
  cd target/release-proof
  sha256sum effortless-lsp-0.0.1.crate > SHA256SUMS
  {
    printf 'source=%s\ncrate=effortless-lsp\nversion=0.0.1\n' "$GITHUB_SHA"
    rustc --version
    cargo --version
  } > provenance.txt
)
{
  echo '## Qualified effortless-lsp 0.0.1'
  printf 'Source: `%s`\n\n' "$GITHUB_SHA"
  echo 'Source tests, packaged tests/docs, outside consumer, and publication dry run passed.'
  echo '```text'
  cat target/release-proof/SHA256SUMS target/release-proof/provenance.txt
  echo '```'
} >> "$GITHUB_STEP_SUMMARY"
