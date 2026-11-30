"""Verify published bytes and retain registry evidence; never retry an upload."""

import hashlib
import json
import os
from pathlib import Path
import sys
import time
import urllib.error
import urllib.request

proof = Path(sys.argv[1])
optional = "--if-present" in sys.argv[2:]
expected = (proof / "SHA256SUMS").read_text().split()[0]
expected_owner = os.environ["EXPECTED_OWNER"].strip()
assert expected_owner, "Provide the intended crates.io owner login"
base = "https://crates.io/api/v1/crates/effortless-lsp"


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "effortless-lsp-release/0.0.1 (github.com/EffortlessMetrics/effortless-lsp)"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


for attempt in range(12):
    try:
        release = json.loads(get(base + "/0.0.1"))["version"]
        assert release["num"] == "0.0.1" and not release["yanked"]
        downloaded = get(base + "/0.0.1/download")
        digest = hashlib.sha256(downloaded).hexdigest()
        assert digest == expected, f"Registry archive differs: {digest} != {expected}"
        entries = [json.loads(line) for line in get("https://index.crates.io/ef/fo/effortless-lsp").splitlines()]
        entry = next(item for item in entries if item["vers"] == "0.0.1")
        assert entry["cksum"] == expected and not entry["yanked"]
        owners = json.loads(get(base + "/owners"))["users"]
        assert any(owner["login"].casefold() == expected_owner.casefold() for owner in owners), (
            f"Expected owner {expected_owner!r} is absent from registry owners"
        )
        break
    except urllib.error.HTTPError as error:
        if optional and error.code == 404 and error.url == base + "/0.0.1":
            with open(os.environ["GITHUB_OUTPUT"], "a") as output:
                output.write("published=false\n")
            sys.exit(0)
        if error.code not in {404, 429, 502, 503, 504} or attempt == 11:
            raise
    except (urllib.error.URLError, TimeoutError, StopIteration):
        if attempt == 11:
            raise
    time.sleep(5)

evidence = {
    "crate": "effortless-lsp", "version": "0.0.1", "sha256": expected,
    "source": os.environ["GITHUB_SHA"],
    "expected_owner": expected_owner,
    "owners": [{"login": owner["login"], "kind": owner.get("kind")} for owner in owners],
    "created_at": release["created_at"],
}
(proof / "registry.json").write_text(json.dumps(evidence, indent=2) + "\n")
with open(os.environ["GITHUB_OUTPUT"], "a") as output:
    output.write("published=true\n")
with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
    summary.write("## Verified crates.io publication\n\n")
    summary.write("The raw registry archive and sparse-index checksum match the qualified archive.\n\n```json\n")
    summary.write(json.dumps(evidence, indent=2) + "\n```\n")
print(json.dumps(evidence, indent=2))
