"""Restartable owner-private GitHub setup using the caller's authorized gh identity."""

import json
import subprocess

REPO = "ZiyFaw/language-learning"


def gh(*args: str) -> str:
    return subprocess.check_output(["gh", *args], text=True)


def main() -> None:
    if gh("api", "user", "--jq", ".login").strip() != "ZiyFaw":
        raise SystemExit("Expected connected GitHub owner ZiyFaw; no changes made")
    lookup = subprocess.run(["gh", "api", f"repos/{REPO}"], capture_output=True, text=True, check=False)
    if lookup.returncode:
        # A 404 may also be hidden access, so do not automatically create after a failed lookup.
        raise SystemExit(
            "Repository unavailable: verify access or explicitly create it private before retrying"
        )
    repo = json.loads(lookup.stdout)
    if repo["owner"]["login"] != "ZiyFaw" or repo["private"] is not True:
        raise SystemExit("Owner/private verification failed; no changes made")
    gh(
        "api",
        "--method",
        "PATCH",
        f"repos/{REPO}",
        "-F",
        "allow_squash_merge=true",
        "-F",
        "delete_branch_on_merge=true",
        "-F",
        "allow_merge_commit=false",
        "-F",
        "allow_rebase_merge=false",
    )
    policy = {
        "required_status_checks": {"strict": True, "contexts": ["ci-gate"]},
        "enforce_admins": True,
        "required_pull_request_reviews": None,
        "restrictions": None,
        "required_conversation_resolution": True,
        "allow_force_pushes": False,
        "allow_deletions": False,
    }
    result = subprocess.run(
        ["gh", "api", "--method", "PUT", f"repos/{REPO}/branches/main/protection", "--input", "-"],
        input=json.dumps(policy),
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode:
        raise SystemExit(
            "Repository settings saved; branch protection unavailable. Record entitlement/access gap; keep owner-controlled merge gate."
        )
    print(f"Verified private repository {REPO}, id {repo['id']}; controls configured")


if __name__ == "__main__":
    main()
