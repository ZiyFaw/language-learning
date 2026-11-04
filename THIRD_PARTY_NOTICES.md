# Third-party provenance and notices

Project source has no public/open-source license grant. Keep the repository private. Dependencies retain their respective licenses; their notices must accompany distributions where required. Lockfiles pin exact dependency versions and transitive sources.

| Component | Upstream | License family / distribution action |
|---|---|---|
| FastAPI, Pydantic, SQLAlchemy, Alembic, httpx, PyJWT, FSRS | Respective PyPI projects in uv.lock | MIT; preserve bundled license notices |
| Python, pytest, Hypothesis | Python Software Foundation / respective PyPI projects | PSF/MIT/MPL as declared by each package; retain upstream notices |
| uv, Ruff | astral-sh | MIT/Apache-2.0; preserve notices |
| boto3/botocore | boto | Apache-2.0; preserve notices |
| psycopg | psycopg | LGPL; review binary distribution obligations |
| Swift, SwiftUI, Apple SDKs | swiftlang / Apple | Swift Apache-2.0 exceptions and Apple SDK agreements respectively |
| GRDB.swift | groue/GRDB.swift | MIT; preserve license |
| React, Vite, TypeScript | respective npm packages | MIT/Apache-2.0 as declared in package lock |
| PostgreSQL | postgresql.org | PostgreSQL License |
| LocalStack Community | localstack/localstack | Apache-2.0 for community sources; use free local capabilities only |
| Terraform | hashicorp/terraform | Version-specific Business Source License terms; no embedded proprietary service keys |

No wordfreq, dictionary, frequency corpus or HSK syllabus dataset is redistributed by default. Production data requires a separately documented source-rights decision. Demo sentences are generated for this authorized development task, labeled unreviewed and kept outside production publication. Their synthetic rank and framework metadata must not be represented as authoritative frequency/HSK data.
