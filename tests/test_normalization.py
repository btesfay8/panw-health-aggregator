import json
import os
from datetime import datetime, timezone
import pytest
from normalize import load_json, normalize_to_utc

def test_load_json_valid(tmp_path):
    file = tmp_path / "test.json"
    file.write_text(json.dumps([{"a": 1}]))
    
    data = load_json(str(file))
    assert data == [{"a": 1}]

def test_load_json_file_not_found():
    data = load_json("missing-file.json")
    assert data == []  # Should return empty list on error

def test_load_json_invalid_json(tmp_path):
    file = tmp_path / "broken.json"
    file.write_text("{not valid json}")
    
    data = load_json(str(file))
    assert data == []  # Should handle JSONDecodeError

def test_normalize_to_utc_pst():
    dt = normalize_to_utc("2023-10-01 23:30:00 PST")
    assert dt.isoformat() == "2023-10-02T06:30:00+00:00"

def test_normalize_to_utc_zulu():
    dt = normalize_to_utc("2023-10-01T07:50:00Z")
    assert dt.isoformat() == "2023-10-01T07:50:00+00:00"

def test_normalize_to_utc_no_tz_assumes_utc():
    dt = normalize_to_utc("2023-10-01 12:00:00")
    assert dt.isoformat() == "2023-10-01T12:00:00+00:00"
