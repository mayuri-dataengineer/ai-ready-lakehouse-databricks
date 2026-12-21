import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from quality_checks import find_duplicate_keys, split_valid_and_quarantine, reconcile

def test_duplicates():
    rows = [{"id": 1}, {"id": 2}, {"id": 1}]
    assert find_duplicate_keys(rows, "id") == [1]

def test_quarantine_keeps_reason():
    valid, bad = split_valid_and_quarantine(
        [{"id": 1, "member": "A"}, {"id": 2, "member": ""}], ["id", "member"])
    assert len(valid) == 1 and len(bad) == 1
    assert "member" in bad[0]["_quarantine_reason"]

def test_reconcile():
    assert reconcile(100, 97, 3)
    assert not reconcile(100, 97, 2)
