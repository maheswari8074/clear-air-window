"""Unit tests for confidence scoring."""
import sys
sys.path.insert(0, '../shared')

from backend.shared.confidence import calculate_confidence, get_confidence_level


def test_perfect_score():
    """0 km and 0 minutes should give 100 confidence."""
    assert calculate_confidence(0, 0) == 100.0


def test_distance_only_penalty():
    """Test distance penalty alone."""
    # 10 km = -50 points
    assert calculate_confidence(10, 0) == 50.0


def test_age_only_penalty():
    """Test age penalty alone."""
    # 100 minutes = -50 points
    assert calculate_confidence(0, 100) == 50.0


def test_combined_penalties():
    """Test combined distance and age penalties."""
    # 5 km = -25, 50 minutes = -25, total = 50
    assert calculate_confidence(5, 50) == 50.0


def test_distance_penalty_capped():
    """Distance penalty should cap at -50."""
    # 20 km would be -100, but capped at -50
    # So 100 - 50 - 0 = 50
    assert calculate_confidence(20, 0) == 50.0
    
    # 100 km should also cap at -50
    assert calculate_confidence(100, 0) == 50.0


def test_age_penalty_capped():
    """Age penalty should cap at -50."""
    # 200 minutes would be -100, but capped at -50
    # So 100 - 0 - 50 = 50
    assert calculate_confidence(0, 200) == 50.0
    
    # 1000 minutes should also cap at -50
    assert calculate_confidence(0, 1000) == 50.0


def test_minimum_score():
    """Score should never go below 0."""
    # Both penalties maxed out: 100 - 50 - 50 = 0
    assert calculate_confidence(50, 360) == 0.0
    
    # Even with excessive penalties
    assert calculate_confidence(100, 1000) == 0.0


def test_typical_good_scenario():
    """Nearby station with fresh data."""
    # 2 km = -10, 10 minutes = -5, total = 85
    confidence = calculate_confidence(2, 10)
    assert 84 <= confidence <= 86


def test_typical_poor_scenario():
    """Far station with old data."""
    # 15 km = -50 (capped), 200 minutes = -50 (capped), total = 0
    confidence = calculate_confidence(15, 200)
    assert confidence == 0.0


def test_high_confidence_level():
    """Score >= 70 should be high confidence."""
    assert get_confidence_level(100) == "high"
    assert get_confidence_level(85) == "high"
    assert get_confidence_level(70) == "high"


def test_medium_confidence_level():
    """Score 40-69 should be medium confidence."""
    assert get_confidence_level(69) == "medium"
    assert get_confidence_level(55) == "medium"
    assert get_confidence_level(40) == "medium"


def test_low_confidence_level():
    """Score < 40 should be low confidence."""
    assert get_confidence_level(39) == "low"
    assert get_confidence_level(20) == "low"
    assert get_confidence_level(0) == "low"


def test_confidence_boundaries():
    """Test exact boundary values."""
    assert get_confidence_level(70.0) == "high"
    assert get_confidence_level(69.9) == "medium"
    assert get_confidence_level(40.0) == "medium"
    assert get_confidence_level(39.9) == "low"


def test_score_precision():
    """Confidence should be rounded to 1 decimal place."""
    confidence = calculate_confidence(1.5, 15)
    assert confidence == round(confidence, 1)
