"""Restore a disposable fixture database into a uniquely named local test database.

Requires the explicit fixture-only flag. Never rewrites or drops the source.
The encrypted/PITR staging recovery acceptance is a separate operation.
"""

import argparse
import json
import re
import subprocess
import tempfile
import time
from pathlib import Path
from uuid import uuid4


LEARNER_TABLES = (
    "accounts",
    "cycles",
    "attempts",
    "assessments",
    "review_events",
    "progress",
    "opportunities",
    "writing_submissions",
)


def require_learner_state(counts: dict[str, int]) -> None:
    missing = [table for table in LEARNER_TABLES if counts.get("public." + table, 0) < 1]
    if missing:
        raise SystemExit("Populated synthetic learner state required: " + ", ".join(missing))


def compare_snapshot(source, restored, unchanged) -> None:
    if source != restored:
        raise SystemExit("Restored rows differ from source; investigate counts and content")
    if source != unchanged:
        raise SystemExit("Source changed during drill; quiesce fixture writers and rerun")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--container", required=True)
    parser.add_argument("--source", choices=["backend_test", "language_learning"], required=True)
    parser.add_argument("--execute-local-fixture-drill", action="store_true", required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument(
        "--require-learner-state",
        action="store_true",
        help="Require populated synthetic accounts, evidence and progress",
    )
    args = parser.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,100}", args.container):
        raise SystemExit("Invalid container name")
    target = "ll_restore_" + uuid4().hex
    prefix = ["docker", "exec", args.container]

    def query(database: str, sql: str) -> str:
        return subprocess.check_output(
            [*prefix, "psql", "-U", "learner", "-d", database, "-At", "-v", "ON_ERROR_STOP=1", "-c", sql],
            text=True,
        ).strip()

    def snapshot(database: str) -> dict[str, tuple[int, str]]:
        tables = query(
            database,
            "SELECT quote_ident(schemaname)||'.'||quote_ident(tablename) "
            "FROM pg_tables WHERE schemaname='public' ORDER BY 1",
        ).splitlines()
        result = {}
        for table in tables:
            # Hash full rows inside PostgreSQL, in deterministic multiset order. These
            # checksums detect content corruption, not cryptographic authenticity.
            value = query(
                database,
                f"SELECT count(*) || ':' || "
                "md5(coalesce(string_agg(h, '' ORDER BY h), '')) "
                f"FROM (SELECT md5(to_jsonb(t)::text) h FROM {table} t) row_hashes",
            )
            count, digest = value.split(":", 1)
            result[table] = (int(count), digest)
        return result

    started = time.monotonic()
    source_snapshot = snapshot(args.source)
    source_counts = {table: row[0] for table, row in source_snapshot.items()}
    if args.require_learner_state:
        require_learner_state(source_counts)
    if not source_counts:
        raise SystemExit("Refusing empty source: no relational fixture schema to verify")
    with tempfile.TemporaryDirectory(prefix="language-restore-") as folder:
        archive = Path(folder) / "fixture.dump"
        with archive.open("wb") as output:
            subprocess.run(
                [*prefix, "pg_dump", "-U", "learner", "-d", args.source, "-Fc", "--no-owner", "--no-acl"],
                stdout=output,
                check=True,
            )
        created = False
        try:
            subprocess.run([*prefix, "createdb", "-U", "learner", target], check=True)
            created = True
            with archive.open("rb") as data:
                subprocess.run(
                    [
                        "docker",
                        "exec",
                        "-i",
                        args.container,
                        "pg_restore",
                        "-U",
                        "learner",
                        "-d",
                        target,
                        "--exit-on-error",
                        "--no-owner",
                        "--no-acl",
                    ],
                    stdin=data,
                    check=True,
                )
            restored_snapshot = snapshot(target)
            compare_snapshot(source_snapshot, restored_snapshot, snapshot(args.source))
            restored_counts = {table: row[0] for table, row in restored_snapshot.items()}
            source_revision = query(args.source, "SELECT version_num FROM alembic_version ORDER BY 1")
            restored_revision = query(target, "SELECT version_num FROM alembic_version ORDER BY 1")
            if source_revision != restored_revision:
                raise SystemExit("Migration revision differs after restore")
            report = {
                "scope": "local synthetic fixture logical backup; not staging PITR or RPO proof",
                "state": "passed",
                "table_count": len(restored_counts),
                "row_counts": restored_counts,
                "migration_revision": restored_revision,
                "elapsed_seconds": round(time.monotonic() - started, 3),
                "row_content_verified": True,
                "populated_learner_state_required": args.require_learner_state,
                "source_database_unchanged": True,
                "restored_database_removed": True,
            }
        finally:
            if created:
                subprocess.run([*prefix, "dropdb", "-U", "learner", target], check=True)
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2) + "\n")
        print(f"Verified restore of {len(restored_counts)} fixture tables; isolated target removed")


if __name__ == "__main__":
    main()
