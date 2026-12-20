import pytest

from cdr_intel.models import CallRecord, ValidationError, normalize_number


def test_normalize_variants():
    for raw in ("03001234567", "+923001234567", "923001234567", "0300-123 4567"):
        assert normalize_number(raw) == "03001234567"


@pytest.mark.parametrize("bad", ["", "123", "0400123456", "03001234", "abc"])
def test_normalize_rejects(bad):
    with pytest.raises(ValidationError):
        normalize_number(bad)


def test_record_rules():
    ok = CallRecord.from_row({"caller": "03001111111", "receiver": "03002222222", "duration": "5"})
    assert ok.duration == 5
    with pytest.raises(ValidationError):
        CallRecord.from_row({"caller": "03001111111", "receiver": "03001111111", "duration": "5"})
    with pytest.raises(ValidationError):
        CallRecord.from_row({"caller": "03001111111", "receiver": "03002222222", "duration": "-1"})
