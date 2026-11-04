"""Pure guards; actual PostgreSQL restore remains a separate root-run drill."""

import pytest

from scripts.ops.local_restore_drill import LEARNER_TABLES, compare_snapshot, require_learner_state


def test_restore_rejects_same_count_with_different_content_and_source_changes():
    original = {"public.progress": (1, "before")}
    changed = {"public.progress": (1, "after")}
    compare_snapshot(original, original, original)
    with pytest.raises(SystemExit, match="Restored rows differ"):
        compare_snapshot(original, changed, original)
    with pytest.raises(SystemExit, match="Source changed"):
        compare_snapshot(original, original, changed)


def test_empty_learner_tables_cannot_establish_populated_recovery():
    populated = {"public." + table: 1 for table in LEARNER_TABLES}
    require_learner_state(populated)
    with pytest.raises(SystemExit, match="review_events"):
        require_learner_state(populated | {"public.review_events": 0})
    with pytest.raises(SystemExit, match="accounts"):
        require_learner_state({"public.assets": 20})
