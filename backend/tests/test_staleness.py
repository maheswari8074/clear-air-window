"""Unit tests for staleness categorization."""
import sys
sys.path.insert(0, '../shared')

from backend.shared.staleness import categorize_staleness, get_staleness_color


def test_fresh_zero_minutes():
    """0 minutes should be fresh."""
    assert categorize_staleness(0) == "fresh"


def test_fresh_boundary_below():
    """59 minutes should be fresh."""
    assert categorize_staleness(59) == "fresh"


def test_ageing_boundary_start():
    """60 minutes should be ageing."""
    assert categorize_staleness(60) == "ageing"


def test_ageing_mid_range():
    """120 minutes should be ageing."""
    assert categorize_staleness(120) == "ageing"


def test_ageing_boundary_end():
    """180 minutes should be ageing."""
    assert categorize_staleness(180) == "ageing"


def test_stale_boundary_start():
    """181 minutes should be stale."""
    assert categorize_staleness(181) == "stale"


def test_stale_very_old():
    """Very old data (1000 minutes) should be stale."""
    assert categorize_staleness(1000) == "stale"


def test_fresh_color():
    """Fresh should return green color."""
    assert get_staleness_color("fresh") == "#10b981"


def test_ageing_color():
    """Ageing should return yellow color."""
    assert get_staleness_color("ageing") == "#f59e0b"


def test_stale_color():
    """Stale should return red color."""
    assert get_staleness_color("stale") == "#ef4444"


def test_invalid_staleness_color():
    """Invalid staleness should return gray fallback."""
    assert get_staleness_color("invalid") == "#6b7280"


def test_all_categories_distinct():
    """All three categories should have different colors."""
    fresh_color = get_staleness_color("fresh")
    ageing_color = get_staleness_color("ageing")
    stale_color = get_staleness_color("stale")
    
    assert fresh_color != ageing_color
    assert ageing_color != stale_color
    assert fresh_color != stale_color
