from metrics import analyze_correlation

def test_analyze_basic():
    merged = {
        "2023-10-01": {"sleep_hours": 7.0, "calories": 450},
        "2023-10-02": {"sleep_hours": 5.0, "calories": 300},
    }
    assert analyze_correlation(merged) == 300

def test_analyze_none():
    merged = {
        "2023-10-01": {"sleep_hours": 7.0, "calories": 450},
    }
    assert analyze_correlation(merged) == 0

def test_analyze_multiple_days():
    merged = {
        "2023-10-01": {"sleep_hours": 5.0, "calories": 200},
        "2023-10-02": {"sleep_hours": 4.0, "calories": 600},
    }
    assert analyze_correlation(merged) == 400

def test_analyze_custom_threshold():
    merged = {
        "2023-10-01": {"sleep_hours": 6.5, "calories": 200},
    }
    assert analyze_correlation(merged, threshold=7) == 200
