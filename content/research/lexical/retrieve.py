#!/usr/bin/env python3
"""Retrieve the publisher's explicit CC-CEDICT export and verify pinned bytes.

Run only in a network-authorized environment. A newer upstream snapshot is a new
source version; never replace the pin silently. Prefer the retained snapshot.
"""
import argparse
import hashlib
import pathlib
import urllib.request

URL = "https://www.mdbg.net/chinese/export/cedict/cedict_1_0_ts_utf-8_mdbg.txt.gz"
SHA256 = "2ec9a065cee371c2ee6a75adda056deef979ee336a7ae45b3d25f2ef2e6d427f"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=pathlib.Path)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    if args.verify_only:
        data = args.output.read_bytes()
    else:
        request = urllib.request.Request(URL, headers={"User-Agent": "CC-CEDICT licensed export retrieval"})
        with urllib.request.urlopen(request, timeout=30) as response:
            data = response.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SHA256:
        raise SystemExit(f"PIN MISMATCH: expected {SHA256}; got {digest}. Obtain retained snapshot or allocate a new source version.")
    if not args.verify_only:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(data)
    print(f"verified {SHA256} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
