from datetime import datetime, timezone
from merge import merge_data

def dt(year, month, day, hour=0, minute=0):
    return datetime(year, month, day, hour, minute, tzinfo=timezone.utc)

def test_merge_sleep_only():
    sleep = [{"sleep_start": "2023-10-01T07:50:00Z", "hours_slept": 7.0}]
    workouts = []

    result = merge_data(sleep, workouts)
    assert result["2023-10-01"]["sleep_hours"] == 7.0
    assert result["2023-10-01"]["calories"] == 0
    assert result["2023-10-01"]["workouts"] == []


def test_merge_workouts_only():
    sleep = []
    workouts = [{"workout_time": "2023-10-01 18:00:00 PST", "calories_burned": 450, "workout_type": "cardio"}]

    result = merge_data(sleep, workouts)
    assert result["2023-10-02"]["calories"] == 450  # PST → UTC moves to next day
    assert result["2023-10-02"]["sleep_hours"] == 0
    assert result["2023-10-02"]["workouts"] == ["cardio"]


def test_merge_day_boundary():
    sleep = [{"sleep_start": "2023-10-02T06:40:00Z", "hours_slept": 5.2}]
    workouts = [{"workout_time": "2023-10-01 23:30:00 PST", "calories_burned": 300, "workout_type": "strength"}]

    result = merge_data(sleep, workouts)
    assert result["2023-10-02"]["sleep_hours"] == 5.2
    assert result["2023-10-02"]["calories"] == 300
    assert result["2023-10-02"]["workouts"] == ["strength"]


def test_merge_multiple_sleep_entries():
    sleep = [
        {"sleep_start": "2023-10-01T01:00:00Z", "hours_slept": 2.0},
        {"sleep_start": "2023-10-01T10:00:00Z", "hours_slept": 5.0},
    ]
    workouts = []

    result = merge_data(sleep, workouts)
    assert result["2023-10-01"]["sleep_hours"] == 7.0
