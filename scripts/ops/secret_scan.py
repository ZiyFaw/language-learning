"""Reject recognizable credentials in tracked text, without printing secret values.

This defense-in-depth scan does not establish absence of every possible secret.
It scans Git-tracked files rather than the environment or credential stores.
"""

import re
import subprocess
from pathlib import Path

PATTERNS = {
    "private key": re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "GitHub credential": re.compile(rb"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})"),
    "AWS access key": re.compile(rb"(?:AKIA|ASIA)[A-Z0-9]{16}"),
    "provider secret": re.compile(rb"sk-(?:proj-)?[A-Za-z0-9_-]{40,}"),
}


def main() -> int:
    failed = False
    files = subprocess.check_output(["git", "ls-files", "-z"]).split(b"\0")
    for filename in files:
        if not filename:
            continue
        path = Path(filename.decode())
        if not path.is_file():
            continue
        data = path.read_bytes()
        for kind, pattern in PATTERNS.items():
            if pattern.search(data):
                print(f"Possible {kind} in {path}; value redacted")
                failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
