"""
Data Processing & Cleaning Module for Digital Twin for Personal Health.
Satisfies:
- FR-05: Remove duplicates and mark missing or out-of-range values before analysis.
- US-05:
    * Given duplicate records, only one copy is kept.
    * Given a heart rate outside 30 to 220 bpm, it is excluded from analysis.
    * Given missing days, when viewing trends, those days are shown as missing (null), not zero.
"""
from typing import Any, Dict, List, Optional, Tuple

# Acceptable physiological boundaries
PHYSIOLOGICAL_BOUNDS = {
    "heart_rate": (30.0, 220.0),       # bpm (FR-05)
    "resting_heart_rate": (35.0, 130.0), # bpm
    "sleep_duration": (0.0, 24.0),       # hours
    "steps": (0, 100000)                # steps per day
}

def is_value_in_range(metric_name: str, value: Optional[float]) -> bool:
    """Validates if a numeric health value is within realistic biological limits."""
    if value is None:
        return False
    if metric_name not in PHYSIOLOGICAL_BOUNDS:
        return True
    min_val, max_val = PHYSIOLOGICAL_BOUNDS[metric_name]
    return min_val <= value <= max_val

def clean_and_validate_record(record: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
    """
    Cleans an ingested biometric data record:
    - Filters out-of-range numbers, replacing them with None (excluded from analysis).
    - Preserves missing values as None instead of corrupting them to 0.
    Returns the cleaned dictionary and a list of cleaning warnings.
    """
    cleaned = dict(record)
    warnings = []

    # 1. Heart Rate (30 to 220 bpm)
    if "heart_rate" in cleaned and cleaned["heart_rate"] is not None:
        try:
            val = float(cleaned["heart_rate"])
            if not is_value_in_range("heart_rate", val):
                warnings.append(f"Heart rate {val} bpm outside valid bounds (30-220 bpm). Excluded from analysis.")
                cleaned["heart_rate"] = None
            else:
                cleaned["heart_rate"] = round(val, 1)
        except (ValueError, TypeError):
            cleaned["heart_rate"] = None

    # 2. Resting Heart Rate
    if "resting_heart_rate" in cleaned and cleaned["resting_heart_rate"] is not None:
        try:
            val = float(cleaned["resting_heart_rate"])
            if not is_value_in_range("resting_heart_rate", val):
                warnings.append(f"Resting HR {val} bpm out of bounds (35-130 bpm). Excluded from analysis.")
                cleaned["resting_heart_rate"] = None
            else:
                cleaned["resting_heart_rate"] = round(val, 1)
        except (ValueError, TypeError):
            cleaned["resting_heart_rate"] = None

    # 3. Sleep Duration (0 - 24 hrs)
    if "sleep_duration" in cleaned and cleaned["sleep_duration"] is not None:
        try:
            val = float(cleaned["sleep_duration"])
            if not is_value_in_range("sleep_duration", val):
                warnings.append(f"Sleep duration {val}h out of bounds (0-24h). Excluded from analysis.")
                cleaned["sleep_duration"] = None
            else:
                cleaned["sleep_duration"] = round(val, 2)
        except (ValueError, TypeError):
            cleaned["sleep_duration"] = None

    # 4. Steps (0 - 100,000)
    if "steps" in cleaned and cleaned["steps"] is not None:
        try:
            val = int(cleaned["steps"])
            if not is_value_in_range("steps", val):
                warnings.append(f"Steps {val} out of bounds (0-100,000). Excluded from analysis.")
                cleaned["steps"] = None
            else:
                cleaned["steps"] = val
        except (ValueError, TypeError):
            cleaned["steps"] = None

    return cleaned, warnings

def deduplicate_records(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Given duplicate records (same user_id & date_str / timestamp),
    preserves only the latest or most complete entry.
    """
    seen = {}
    for r in records:
        key = (r.get("user_id"), r.get("date_str") or r.get("timestamp")[:10])
        # If duplicate seen, keep the one with fewer null values
        if key in seen:
            prev = seen[key]
            prev_valid = sum(1 for v in [prev.get("heart_rate"), prev.get("resting_heart_rate"), prev.get("sleep_duration"), prev.get("steps")] if v is not None)
            curr_valid = sum(1 for v in [r.get("heart_rate"), r.get("resting_heart_rate"), r.get("sleep_duration"), r.get("steps")] if v is not None)
            if curr_valid >= prev_valid:
                seen[key] = r
        else:
            seen[key] = r
    return list(seen.values())
