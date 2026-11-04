#!/bin/bash
set -euo pipefail
: "${RUNNER_TEMP:?GitHub runner temporary directory is required}"
: "${DATABASE_URL:?An isolated loopback test database URL is required}"
case "$DATABASE_URL" in
  postgresql+psycopg://learner@127.0.0.1:55433/language_learning) ;;
  *) echo 'Refusing unexpected UI test database'; exit 1 ;;
esac
if ! brew list --versions postgresql@16 >/dev/null 2>&1; then
  brew install postgresql@16
fi
pg_bin="$(brew --prefix postgresql@16)/bin"
"$pg_bin/initdb" -D "$RUNNER_TEMP/language-learning-postgres" -U learner --auth=trust --encoding=UTF8
"$pg_bin/pg_ctl" -D "$RUNNER_TEMP/language-learning-postgres" -l "$RUNNER_TEMP/postgres-ui.log" -o '-h 127.0.0.1 -p 55433' start
"$pg_bin/createdb" -h 127.0.0.1 -p 55433 -U learner language_learning
uv sync --frozen
uv run alembic -c services/api/alembic.ini upgrade head
uv run python -m services.api.app.seed --demo
uv run uvicorn services.api.app.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log > "$RUNNER_TEMP/api-ui.log" 2>&1 &
echo "$!" > "$RUNNER_TEMP/api-ui.pid"
uv run python -m services.workers > "$RUNNER_TEMP/worker-ui.log" 2>&1 &
echo "$!" > "$RUNNER_TEMP/worker-ui.pid"
uv run python - <<'PY'
import time
import urllib.request
end = time.monotonic() + 30
while time.monotonic() < end:
    try:
        with urllib.request.urlopen('http://127.0.0.1:8000/health/ready', timeout=1) as response:
            if response.status == 200:
                break
    except OSError:
        pass
    time.sleep(1)
else:
    raise SystemExit('Loopback backend failed readiness within 30 seconds')
PY
