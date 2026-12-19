"""Data staleness categorization."""


def categorize_staleness(data_age_minutes: int) -> str:
    """
    Categorize data age into fresh, ageing, or stale.
    
    Args:
        data_age_minutes: Age of data in minutes
    
    Returns:
        Category: "fresh" (<60 min), "ageing" (60-180 min), or "stale" (>180 min)
    """
    if data_age_minutes < 60:
        return "fresh"
    elif data_age_minutes <= 180:
        return "ageing"
    else:
        return "stale"


def get_staleness_color(staleness: str) -> str:
    """
    Get hex color code for staleness category.
    
    Args:
        staleness: Category ("fresh", "ageing", or "stale")
    
    Returns:
        Hex color code for UI display
    """
    colors = {
        "fresh": "#10b981",    # green
        "ageing": "#f59e0b",   # yellow
        "stale": "#ef4444"     # red
    }
    return colors.get(staleness, "#6b7280")  # gray fallback
