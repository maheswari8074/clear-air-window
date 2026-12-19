"""Air quality forecast parsing and best window selection."""
from datetime import datetime, timedelta
from typing import Dict, List, Optional


def parse_forecast(forecast_data: dict) -> List[Dict]:
    """
    Parse Open-Meteo forecast response into structured hourly readings.
    
    Args:
        forecast_data: Response from Open-Meteo API
    
    Returns:
        List of dicts with 'time' (datetime) and 'pm25' (float) keys
    """
    if not forecast_data or 'hourly' not in forecast_data:
        return []
    
    hourly = forecast_data['hourly']
    times = hourly.get('time', [])
    pm25_values = hourly.get('pm2_5', [])
    
    readings = []
    for time_str, pm25 in zip(times, pm25_values):
        try:
            # Parse ISO format datetime
            dt = datetime.fromisoformat(time_str.replace('Z', '+00:00'))
            readings.append({
                'time': dt,
                'pm25': float(pm25) if pm25 is not None else None
            })
        except (ValueError, TypeError):
            continue
    
    return readings


def find_best_window(forecast_hours: List[Dict], exclude_dark: bool = True) -> Optional[Dict]:
    """
    Find the best consecutive 2-hour practice window.
    
    Args:
        forecast_hours: List of hourly readings from parse_forecast
        exclude_dark: If True, exclude 10 PM - 6 AM hours
    
    Returns:
        Dict with 'start_time', 'end_time', 'avg_pm25', or None if no valid window
    """
    if len(forecast_hours) < 2:
        return None
    
    best_window = None
    best_avg = float('inf')
    
    for i in range(len(forecast_hours) - 1):
        hour1 = forecast_hours[i]
        hour2 = forecast_hours[i + 1]
        
        # Skip if data is missing
        if hour1['pm25'] is None or hour2['pm25'] is None:
            continue
        
        # Check if consecutive hours
        if (hour2['time'] - hour1['time']).total_seconds() != 3600:
            continue
        
        # Exclude dark hours if requested
        if exclude_dark:
            start_hour = hour1['time'].hour
            end_hour = hour2['time'].hour
            # Exclude 10 PM (22) through 5 AM (5)
            if start_hour >= 22 or start_hour < 6 or end_hour >= 22 or end_hour < 6:
                continue
        
        # Calculate average PM2.5
        avg_pm25 = (hour1['pm25'] + hour2['pm25']) / 2
        
        # Update best window if this is better
        if avg_pm25 < best_avg:
            best_avg = avg_pm25
            best_window = {
                'start_time': hour1['time'],
                'end_time': hour2['time'] + timedelta(hours=1),  # End of second hour
                'avg_pm25': round(avg_pm25, 1)
            }
    
    return best_window


def generate_recommendation(ground_name: str, window: Optional[Dict], confidence: float) -> str:
    """
    Generate plain-language recommendation sentence.
    
    Args:
        ground_name: Name of the cricket ground
        window: Best window dict from find_best_window
        confidence: Confidence score (0-100)
    
    Returns:
        Human-readable recommendation sentence
    """
    if not window:
        return f"{ground_name}: No suitable practice window found in forecast."
    
    start = window['start_time']
    pm25 = window['avg_pm25']
    
    # Determine air quality descriptor
    if pm25 < 50:
        quality = "excellent"
    elif pm25 < 100:
        quality = "good"
    elif pm25 < 150:
        quality = "moderate"
    else:
        quality = "poor"
    
    # Determine confidence descriptor
    if confidence >= 70:
        conf_text = "high confidence"
    elif confidence >= 40:
        conf_text = "medium confidence"
    else:
        conf_text = "low confidence"
    
    # Format time
    day_text = "today" if start.date() == datetime.now().date() else start.strftime("%A")
    time_text = start.strftime("%I %p").lstrip('0').lower()
    
    return f"{ground_name} shows {quality} air quality {day_text} at {time_text} ({conf_text})"
