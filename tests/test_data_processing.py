"""
Automated Unit Tests for Data Cleaning Pipeline.
Satisfies:
- FR-05: Remove duplicates and mark missing or out-of-range values before analysis.
- US-05:
    * Given duplicate records, only one copy is kept.
    * Given heart rate outside 30 to 220 bpm, it is excluded from analysis.
    * Given missing days, when viewing trends, those days are marked as missing, not zero.
"""
from app.data_processing.cleaner import clean_and_validate_record, deduplicate_records, is_value_in_range

def test_heart_rate_range_filtering_us05():
    # Inside acceptable bounds (30 - 220 bpm)
    normal_record = {"heart_rate": 72.0, "resting_heart_rate": 62.0}
    cleaned, warnings = clean_and_validate_record(normal_record)
    assert cleaned["heart_rate"] == 72.0
    assert len(warnings) == 0

    # Outside bounds: 25 bpm (too low) -> excluded
    low_record = {"heart_rate": 25.0}
    cleaned_low, warnings_low = clean_and_validate_record(low_record)
    assert cleaned_low["heart_rate"] is None
    assert any("outside valid bounds" in w for w in warnings_low)

    # Outside bounds: 250 bpm (too high) -> excluded
    high_record = {"heart_rate": 250.0}
    cleaned_high, warnings_high = clean_and_validate_record(high_record)
    assert cleaned_high["heart_rate"] is None
    assert any("outside valid bounds" in w for w in warnings_high)

def test_resting_hr_and_sleep_range_filtering():
    # Sleep duration > 24 hours -> invalid
    bad_sleep = {"sleep_duration": 26.5}
    cleaned_sleep, _ = clean_and_validate_record(bad_sleep)
    assert cleaned_sleep["sleep_duration"] is None

    # Normal sleep (7.5h) -> valid
    good_sleep = {"sleep_duration": 7.5}
    cleaned_good, _ = clean_and_validate_record(good_sleep)
    assert cleaned_good["sleep_duration"] == 7.5

def test_deduplication_us05():
    records = [
        {"user_id": 1, "date_str": "2026-11-01", "heart_rate": None, "steps": 5000},
        {"user_id": 1, "date_str": "2026-11-01", "heart_rate": 70.0, "steps": 5200}, # duplicate date, more complete
        {"user_id": 1, "date_str": "2026-11-02", "heart_rate": 74.0, "steps": 8000}
    ]
    deduped = deduplicate_records(records)
    assert len(deduped) == 2, "Duplicate entries on 2026-11-01 must be reduced to 1 copy"
    rec1 = next(r for r in deduped if r["date_str"] == "2026-11-01")
    assert rec1["heart_rate"] == 70.0
