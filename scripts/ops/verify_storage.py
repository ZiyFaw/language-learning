"""Exercise the production storage adapter against an explicitly local HTTP emulator.

Only synthetic, unique learner-prefixed objects are created and erased. This is SDK
interoperability evidence, never AWS IAM, KMS, durability or production validation.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import urlopen
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from services.api.app.config import Settings  # noqa: E402
from services.api.app.media import MediaStore  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--endpoint", required=True)
    parser.add_argument("--bucket", default="language-learning-development")
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    endpoint = urlparse(args.endpoint)
    if endpoint.scheme != "http" or endpoint.hostname not in {"localhost", "127.0.0.1"}:
        raise SystemExit("This probe is restricted to an explicitly local emulator")
    store = MediaStore(Settings(media_bucket=args.bucket, object_endpoint=args.endpoint))
    if store.client.get_bucket_versioning(Bucket=args.bucket).get("Status") != "Enabled":
        raise SystemExit("Enable versioning on the disposable emulator bucket first")
    key = "learners/storage-contract-" + uuid4().hex + "/synthetic.bin"
    adjacent = key + ".adjacent"
    checks = []
    try:
        store.put(key, b"synthetic version one", "application/octet-stream")
        store.put(key, b"synthetic version two", "application/octet-stream")
        store.client.delete_object(Bucket=args.bucket, Key=key)
        marker_state = store.client.list_object_versions(Bucket=args.bucket, Prefix=key)
        assert len(marker_state.get("Versions", [])) == 2 and marker_state.get("DeleteMarkers")
        checks.append("multiple_versions_and_delete_marker")
        adjacent_data = b"synthetic adjacent object must survive exact-key erasure"
        digest = store.put(adjacent, adjacent_data, "application/octet-stream")
        descriptor = store.url(adjacent)
        assert descriptor["expires_in"] == 300 and descriptor["checksum"] == digest
        with urlopen(descriptor["url"], timeout=5) as response:
            assert hashlib.sha256(response.read()).hexdigest() == digest
        checks.append("signed_http_read_and_integrity_metadata")
        store.delete(key)
        remaining = store.client.list_object_versions(Bucket=args.bucket, Prefix=key)
        assert all(
            entry["Key"] != key
            for entry in remaining.get("Versions", []) + remaining.get("DeleteMarkers", [])
        )
        assert store.read(adjacent) == adjacent_data
        checks.append("all_versions_erased_without_adjacent_prefix_damage")
        try:
            store.delete("content/not-created-by-this-probe")
        except ValueError:
            checks.append("content_namespace_erasure_rejected")
        else:
            raise AssertionError("Learner erasure admitted immutable content")
    finally:
        store.delete(key)
        store.delete(adjacent)
    remaining = store.client.list_object_versions(Bucket=args.bucket, Prefix=key)
    assert not remaining.get("Versions") and not remaining.get("DeleteMarkers")
    checks.append("repeat_erasure_leaves_no_delete_markers")
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(
        json.dumps(
            {"scope": "local HTTP emulator, not live AWS", "state": "passed", "checks": checks}, indent=2
        )
        + "\n"
    )
    print(f"Passed {len(checks)} local storage adapter checks; synthetic objects erased")


if __name__ == "__main__":
    main()
