"""Data-quality checks shared by Silver and Gold layers."""
from collections import Counter

def find_duplicate_keys(rows, key):
    """Return keys that appear more than once."""
    counts = Counter(row[key] for row in rows)
    return sorted(k for k, c in counts.items() if c > 1)

def split_valid_and_quarantine(rows, required_fields):
    """Split rows into valid rows and quarantined rows with a reason."""
    valid, quarantine = [], []
    for row in rows:
        missing = [f for f in required_fields if row.get(f) in (None, "")]
        if missing:
            quarantine.append({**row, "_quarantine_reason": "missing: " + ",".join(missing)})
        else:
            valid.append(row)
    return valid, quarantine

def reconcile(source_count, silver_count, quarantine_count):
    """Every source row must land in Silver or quarantine. Nothing disappears."""
    return source_count == silver_count + quarantine_count
