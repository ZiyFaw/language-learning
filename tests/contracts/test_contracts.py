from itertools import combinations
import pytest
from pydantic import ValidationError
from packages.contracts import Cycle, Preferences, PreferencesUpdate, SKILLS

def test_all_scopes():
    assert Preferences().enabled_modules == list(SKILLS)
    for n in range(1,5):
        for scope in combinations(SKILLS,n):
            c=Cycle(id='c',sense_id='s',required_modules=scope,preference_revision=0)
            assert c.required_modules == scope
            with pytest.raises(ValidationError): c.required_modules=()
    with pytest.raises(ValidationError): Cycle(id='c',sense_id='s',required_modules=(),preference_revision=0)
    assert Preferences(enabled_modules=[]).enabled_modules == []

def test_omission_and_empty_distinct():
    assert 'enabled_modules' not in PreferencesUpdate(expected_revision=0).model_fields_set
    assert PreferencesUpdate(expected_revision=0,enabled_modules=[]).enabled_modules == []
