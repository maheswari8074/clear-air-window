"""Unit tests for forecast parsing and window selection."""
import sys
sys.path.insert(0, '../shared')

from datetime import datetime, timedelta
from backend.shared.forecast import parse_forecast, find_best_window, generate_recommendation


def test_parse_empty_forecast():
    """Empty forecast should return empty list."""
    assert parse_forecast({}) == []
    assert parse_forecast(None) == []


def test_parse_valid_forecast():
    """Valid forecast should parse correctly."""
    forecast_data = {
        'hourly': {
            'time': ['2026-12-20T08:00', '2026-12-20T09:00', '2026-12-20T10:00'],
            'pm2_5': [45.5, 50.0, 55.2]
        }
    }
    
    readings = parse_forecast(forecast_data)
    
    assert len(readings) == 3
    assert readings[0]['pm25'] == 45.5
    assert readings[1]['pm25'] == 50.0
    assert readings[2]['pm25'] == 55.2
    assert isinstance(readings[0]['time'], datetime)


def test_parse_forecast_with_null():
    """Forecast with null PM2.5 should handle gracefully."""
    forecast_data = {
        'hourly': {
            'time': ['2026-12-20T08:00', '2026-12-20T09:00'],
            'pm2_5': [45.5, None]
        }
    }
    
    readings = parse_forecast(forecast_data)
    
    assert len(readings) == 2
    assert readings[0]['pm25'] == 45.5
    assert readings[1]['pm25'] is None


def test_find_best_window_simple():
    """Find best window in simple scenario."""
    readings = [
        {'time': datetime(2026, 12, 20, 8, 0), 'pm25': 60.0},
        {'time': datetime(2026, 12, 20, 9, 0), 'pm25': 50.0},
        {'time': datetime(2026, 12, 20, 10, 0), 'pm25': 40.0},
        {'time': datetime(2026, 12, 20, 11, 0), 'pm25': 30.0},
    ]
    
    window = find_best_window(readings)
    
    assert window is not None
    assert window['start_time'] == datetime(2026, 12, 20, 10, 0)
    assert window['avg_pm25'] == 35.0  # (40 + 30) / 2


def test_find_best_window_exclude_dark():
    """Dark hours should be excluded."""
    readings = [
        {'time': datetime(2026, 12, 20, 4, 0), 'pm25': 10.0},  # Dark (4 AM)
        {'time': datetime(2026, 12, 20, 5, 0), 'pm25': 10.0},  # Dark (5 AM)
        {'time': datetime(2026, 12, 20, 6, 0), 'pm25': 50.0},  # OK (6 AM)
        {'time': datetime(2026, 12, 20, 7, 0), 'pm25': 50.0},  # OK (7 AM)
        {'time': datetime(2026, 12, 20, 22, 0), 'pm25': 20.0}, # Dark (10 PM)
        {'time': datetime(2026, 12, 20, 23, 0), 'pm25': 20.0}, # Dark (11 PM)
    ]
    
    window = find_best_window(readings, exclude_dark=True)
    
    assert window is not None
    # Should pick 6-7 AM window despite worse quality
    assert window['start_time'].hour == 6


def test_find_best_window_no_exclusion():
    """When not excluding dark hours, should find true best."""
    readings = [
        {'time': datetime(2026, 12, 20, 4, 0), 'pm25': 10.0},  # Dark but best
        {'time': datetime(2026, 12, 20, 5, 0), 'pm25': 10.0},
        {'time': datetime(2026, 12, 20, 8, 0), 'pm25': 50.0},
        {'time': datetime(2026, 12, 20, 9, 0), 'pm25': 50.0},
    ]
    
    window = find_best_window(readings, exclude_dark=False)
    
    assert window is not None
    assert window['start_time'].hour == 4  # Best window even if dark


def test_find_best_window_skip_null():
    """Skip hours with null PM2.5 data."""
    readings = [
        {'time': datetime(2026, 12, 20, 8, 0), 'pm25': None},
        {'time': datetime(2026, 12, 20, 9, 0), 'pm25': 50.0},
        {'time': datetime(2026, 12, 20, 10, 0), 'pm25': 40.0},
        {'time': datetime(2026, 12, 20, 11, 0), 'pm25': 30.0},
    ]
    
    window = find_best_window(readings)
    
    assert window is not None
    # Should skip first pair with null
    assert window['start_time'].hour == 10


def test_find_best_window_insufficient_data():
    """Return None if insufficient data."""
    assert find_best_window([]) is None
    
    readings = [{'time': datetime(2026, 12, 20, 8, 0), 'pm25': 50.0}]
    assert find_best_window(readings) is None


def test_generate_recommendation_excellent():
    """Test recommendation for excellent air quality."""
    window = {
        'start_time': datetime(2026, 12, 20, 8, 0),
        'end_time': datetime(2026, 12, 20, 10, 0),
        'avg_pm25': 35.0
    }
    
    rec = generate_recommendation("Test Ground", window, 85)
    
    # New format includes category, not confidence
    assert "Best available window" in rec
    assert "35" in rec
    assert "Moderate" in rec


def test_generate_recommendation_good():
    """Test recommendation for good air quality."""
    window = {
        'start_time': datetime(2026, 12, 20, 8, 0),
        'end_time': datetime(2026, 12, 20, 10, 0),
        'avg_pm25': 75.0
    }
    
    rec = generate_recommendation("Test Ground", window, 55)
    
    # PM2.5 75 is Unhealthy (>55), warns against practice
    assert "Practice not recommended" in rec
    assert "Unhealthy" in rec


def test_generate_recommendation_moderate():
    """Test recommendation for moderate air quality."""
    window = {
        'start_time': datetime(2026, 12, 20, 8, 0),
        'end_time': datetime(2026, 12, 20, 10, 0),
        'avg_pm25': 125.0
    }
    
    rec = generate_recommendation("Test Ground", window, 30)
    
    # PM2.5 125 is Unhealthy (>55), warns against practice
    assert "Practice not recommended" in rec
    assert "Unhealthy" in rec


def test_generate_recommendation_poor():
    """Test recommendation for poor air quality."""
    window = {
        'start_time': datetime(2026, 12, 20, 8, 0),
        'end_time': datetime(2026, 12, 20, 10, 0),
        'avg_pm25': 180.0
    }
    
    rec = generate_recommendation("Test Ground", window, 85)
    
    # PM2.5 180 is Very unhealthy
    assert "Practice not recommended" in rec
    assert "Very unhealthy" in rec


def test_generate_recommendation_no_window():
    """Test recommendation when no window found."""
    rec = generate_recommendation("Test Ground", None, 85)
    
    assert "No suitable practice window" in rec
