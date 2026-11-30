# Publishing the first release

The first release is `effortless-lsp 0.0.1`: usable JSON-RPC ID and error
primitives, with no complete server or runtime claim. It is independent of the
perl-lsp-swarm product release. [Issue #1](https://github.com/EffortlessMetrics/effortless-lsp/issues/1)
tracks the actual publication and registry verification.

## Qualification and rehearsal

The **CI and crate release** workflow runs on pull requests and main. It pins Rust
1.100.0, checks formatting and linting, runs the contract tests and doctest, and
performs `cargo publish --dry-run`. It then tests and documents the actual archive
outside the checkout and runs an outside consumer against that unpacked package.
An explicit `cargo package` retains the archive; modern Cargo does not retain
the publication dry run's intermediate tarball at the final package path.
The run retains a `package-<commit>` artifact with the `.crate`, SHA-256, and
toolchain/source provenance. A fresh runner independently reproduces these bytes
on pull requests and main, without publishing credentials.

After the pull request is merged, open
[the workflow](https://github.com/EffortlessMetrics/effortless-lsp/actions/workflows/release.yml),
select **Run workflow** on `main`, enter the full reviewed main commit as
`expected_sha`, and leave `publish` false. This requalifies that exact commit and
reproduces its archive on a separate runner. It does not need a crates.io token.
Qualification of a pull-request merge commit is not substituted for qualification
of the final main commit: Cargo records the source SHA inside the archive.

## Initial authentication and publication

[crates.io requires an API token for the first publication](https://crates.io/docs/trusted-publishing).
Use the intended maintainer's crates.io account with verified email. Create a
short-lived token restricted to creating `effortless-lsp` and store it as the
repository Actions secret `CARGO_REGISTRY_TOKEN` in
[Actions secrets](https://github.com/EffortlessMetrics/effortless-lsp/settings/secrets/actions).
Do not put the token in source, an issue, workflow input, or logs.

Dispatch the same workflow on the reviewed main SHA with `publish` true and set
`expected_owner` to the intended crates.io owner login (default `EffortlessSteven`). The
same publication can be requested through GitHub's ref-creation API by creating
the dedicated branch `publish/0.0.1` at the exact reviewed `main` commit. That
route uses `EffortlessSteven` as the expected owner and is useful for clients
that support creating branches but not workflow dispatch. Creating the branch
is an explicit publication request; ordinary branches, PRs, and main pushes do
not request publication. Both routes reject a source SHA that differs from
current `main`, and their publishing jobs share one concurrency group.

The fresh release runner checks that the regenerated archive matches the qualified
bytes before the token is made available. Only `cargo publish --locked
--no-verify --package effortless-lsp --registry crates-io` receives the token.
Here `--no-verify` prevents building dependency or package code with credentials;
the preceding credential-free job already performed real package verification.
Cargo repackages during publication; its temporary tarball is not the final
`cargo package` file. The workflow verifies the actual uploaded bytes by comparing
the downloaded raw registry archive and sparse-index checksum against the
qualified SHA-256.

After an attempted upload, the registry check also runs if Cargo times out waiting
for the index. Inspect that result before retrying. A rerun skips uploading an
already-published version only when its bytes match and the intended account is
an owner. A different checksum or owner fails. The workflow records actual
owners and runs a fresh consumer resolving
`effortless-lsp = "=0.0.1"` from crates.io, without a path or Git override.

Record the successful run, source SHA, checksum, owner identity, and
[docs.rs status](https://docs.rs/crate/effortless-lsp/0.0.1) in the release issue.
A pending docs.rs build is separate from a successful crates.io publication.
Then remove/revoke the bootstrap token and configure Trusted Publishing for later
releases if desired. Future versions require updating the explicit `0.0.1`
bootstrap guards and fixtures in a reviewed change.
