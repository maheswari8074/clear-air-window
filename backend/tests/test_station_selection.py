"""Unit tests for station selection logic."""
import unittest
from datetime import datetime, timedelta, timezone


def select_station_with_recent_data(stations_with_readings, max_age_hours=24):
    """
    Select the nearest station that has a reading within max_age_hours.
    
    Args:
        stations_with_readings: List of dicts with 'distance', 'timestamp' keys
        max_age_hours: Maximum age in hours for a reading to be considered recent
    
    Returns:
        Index of selected station, or None if no station has recent data
    """
    now = datetime.now(timezone.utc)
    
    # Sort by distance
    sorted_stations = sorted(enumerate(stations_with_readings), 
                            key=lambda x: x[1]['distance'])
    
    for idx, station_data in sorted_stations:
        station = station_data
        
        # Skip if no timestamp
        if not station.get('timestamp'):
            continue
        
        try:
            # Parse timestamp - handle both with and without Z suffix
            timestamp_str = station['timestamp']
            if timestamp_str.endswith('Z'):
                timestamp_str = timestamp_str[:-1] + '+00:00'
            
            reading_time = datetime.fromisoformat(timestamp_str)
            
            # Ensure it has timezone
            if reading_time.tzinfo is None:
                reading_time = reading_time.replace(tzinfo=timezone.utc)
            
            # Check age
            data_age_hours = (now - reading_time).total_seconds() / 3600
            
            if data_age_hours <= max_age_hours:
                return idx
                
        except (ValueError, AttributeError):
            # Invalid timestamp
            continue
    
    return None


class TestStationSelection(unittest.TestCase):
    """Test station selection with data age filtering."""
    
    def test_selects_nearest_with_recent_data(self):
        """Should select nearest station with data less than 24h old."""
        now = datetime.now(timezone.utc)
        
        stations = [
            {
                'name': 'Station A',
                'distance': 5.0,
                'timestamp': (now - timedelta(hours=2)).isoformat().replace('+00:00', 'Z')
            },
            {
                'name': 'Station B',
                'distance': 3.0,
                'timestamp': (now - timedelta(hours=1)).isoformat().replace('+00:00', 'Z')
            },
            {
                'name': 'Station C',
                'distance': 10.0,
                'timestamp': (now - timedelta(minutes=30)).isoformat().replace('+00:00', 'Z')
            }
        ]
        
        result = select_station_with_recent_data(stations)
        self.assertEqual(result, 1)  # Station B at 3.0 km
    
    def test_skips_stale_data(self):
        """Should skip stations with data older than 24 hours."""
        now = datetime.now(timezone.utc)
        
        stations = [
            {
                'name': 'Station A',
                'distance': 2.0,
                'timestamp': (now - timedelta(hours=48)).isoformat().replace('+00:00', 'Z')  # Too old
            },
            {
                'name': 'Station B',
                'distance': 5.0,
                'timestamp': (now - timedelta(hours=25)).isoformat().replace('+00:00', 'Z')  # Too old
            },
            {
                'name': 'Station C',
                'distance': 8.0,
                'timestamp': (now - timedelta(hours=12)).isoformat().replace('+00:00', 'Z')  # Recent
            }
        ]
        
        result = select_station_with_recent_data(stations)
        self.assertEqual(result, 2)  # Station C, only one with recent data
    
    def test_returns_none_when_no_recent_data(self):
        """Should return None when all stations have stale data."""
        now = datetime.now(timezone.utc)
        
        stations = [
            {
                'name': 'Station A',
                'distance': 2.0,
                'timestamp': (now - timedelta(days=10)).isoformat().replace('+00:00', 'Z')
            },
            {
                'name': 'Station B',
                'distance': 5.0,
                'timestamp': (now - timedelta(hours=48)).isoformat().replace('+00:00', 'Z')
            }
        ]
        
        result = select_station_with_recent_data(stations)
        self.assertIsNone(result)
    
    def test_skips_invalid_timestamps(self):
        """Should skip stations with missing or invalid timestamps."""
        now = datetime.now(timezone.utc)
        
        stations = [
            {
                'name': 'Station A',
                'distance': 2.0,
                'timestamp': None  # Missing
            },
            {
                'name': 'Station B',
                'distance': 4.0,
                'timestamp': 'invalid-date'  # Invalid
            },
            {
                'name': 'Station C',
                'distance': 6.0,
                'timestamp': (now - timedelta(hours=1)).isoformat().replace('+00:00', 'Z')  # Valid
            }
        ]
        
        result = select_station_with_recent_data(stations)
        self.assertEqual(result, 2)  # Station C, only one with valid timestamp
    
    def test_selects_exactly_24h_boundary(self):
        """Should accept reading exactly at 24h boundary."""
        now = datetime.now(timezone.utc)
        
        stations = [
            {
                'name': 'Station A',
                'distance': 3.0,
                'timestamp': (now - timedelta(hours=24)).isoformat().replace('+00:00', 'Z')
            }
        ]
        
        result = select_station_with_recent_data(stations)
        self.assertEqual(result, 0)  # Should accept exactly 24h


if __name__ == '__main__':
    unittest.main()
