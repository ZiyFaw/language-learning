#!/bin/bash
set -eu
: "${RUNNER_TEMP:?GitHub runner temporary directory is required}"
for component in api worker; do
  if [ -f "$RUNNER_TEMP/$component-ui.pid" ]; then
    kill "$(cat "$RUNNER_TEMP/$component-ui.pid")" 2>/dev/null || true
  fi
done
if [ -d "$RUNNER_TEMP/language-learning-postgres" ]; then
  pg_bin="$(brew --prefix postgresql@16)/bin"
  "$pg_bin/pg_ctl" -D "$RUNNER_TEMP/language-learning-postgres" stop -m fast
fi
