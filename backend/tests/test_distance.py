"""Unit tests for distance calculation."""
import sys
sys.path.insert(0, '../shared')

from backend.shared.distance import haversine_distance


def test_same_location():
    """Distance between same coordinates should be 0."""
    distance = haversine_distance(28.6139, 77.2090, 28.6139, 77.2090)
    assert distance == 0.0


def test_known_distance_delhi_to_agra():
    """Test known distance: Delhi to Agra (~230 km)."""
    # Approximate coordinates
    delhi_lat, delhi_lon = 28.6139, 77.2090
    agra_lat, agra_lon = 27.1767, 78.0081
    
    distance = haversine_distance(delhi_lat, delhi_lon, agra_lat, agra_lon)
    
    # Allow 10% tolerance for approximation
    assert 200 < distance < 250


def test_known_distance_delhi_grounds():
    """Test distance between two Delhi cricket grounds."""
    # Feroz Shah Kotla to JLN Stadium (~6 km)
    kotla_lat, kotla_lon = 28.6358, 77.2424
    jln_lat, jln_lon = 28.5828, 77.2365
    
    distance = haversine_distance(kotla_lat, kotla_lon, jln_lat, jln_lon)
    
    # Should be around 6 km
    assert 5 < distance < 8


def test_coordinates_order():
    """Distance should be same regardless of coordinate order."""
    lat1, lon1 = 28.6139, 77.2090
    lat2, lon2 = 28.5828, 77.2365
    
    dist1 = haversine_distance(lat1, lon1, lat2, lon2)
    dist2 = haversine_distance(lat2, lon2, lat1, lon1)
    
    assert dist1 == dist2


def test_equator_distance():
    """Test distance along equator (1 degree longitude ≈ 111 km)."""
    lat, lon1, lon2 = 0, 0, 1
    
    distance = haversine_distance(lat, lon1, lat, lon2)
    
    # Should be close to 111 km
    assert 110 < distance < 112


def test_meridian_distance():
    """Test distance along meridian (1 degree latitude ≈ 111 km)."""
    lat1, lat2, lon = 0, 1, 0
    
    distance = haversine_distance(lat1, lon, lat2, lon)
    
    # Should be close to 111 km
    assert 110 < distance < 112


def test_negative_coordinates():
    """Test with negative (southern/western) coordinates."""
    # Sydney to Melbourne (approximately 714 km)
    sydney_lat, sydney_lon = -33.8688, 151.2093
    melbourne_lat, melbourne_lon = -37.8136, 144.9631
    
    distance = haversine_distance(sydney_lat, sydney_lon, melbourne_lat, melbourne_lon)
    
    # Allow tolerance
    assert 700 < distance < 730


def test_return_type():
    """Distance should be a float rounded to 2 decimals."""
    distance = haversine_distance(28.6139, 77.2090, 28.6150, 77.2100)
    
    assert isinstance(distance, float)
    # Check max 2 decimal places
    assert distance == round(distance, 2)
