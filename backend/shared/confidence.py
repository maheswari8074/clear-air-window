"""Confidence scoring based on distance and data age."""


def calculate_confidence(distance_km: float, data_age_minutes: int) -> float:
    """
    Calculate confidence score based on station distance and data age.
    
    Scoring formula:
    - Base score: 100
    - Distance penalty: -5 points per km (capped at -50)
    - Age penalty: -0.5 points per minute (capped at -50)
    
    Args:
        distance_km: Distance to monitoring station in kilometers
        data_age_minutes: Age of data in minutes
    
    Returns:
        Confidence score from 0 to 100
    """
    base_score = 100.0
    
    # Distance penalty: -5 per km, max -50
    distance_penalty = min(distance_km * 5, 50)
    
    # Age penalty: -0.5 per minute, max -50
    age_penalty = min(data_age_minutes * 0.5, 50)
    
    # Calculate final score
    score = base_score - distance_penalty - age_penalty
    
    # Clamp between 0 and 100
    return max(0.0, min(100.0, round(score, 1)))


def get_confidence_level(confidence: float) -> str:
    """
    Get confidence level label from score.
    
    Args:
        confidence: Confidence score (0-100)
    
    Returns:
        Level: "high" (>=70), "medium" (40-69), or "low" (<40)
    """
    if confidence >= 70:
        return "high"
    elif confidence >= 40:
        return "medium"
    else:
        return "low"
