/**
 * Card displaying ground air quality data and recommendation.
 */
import { ConfidenceBadge } from './ConfidenceBadge';

function formatTimestamp(timestamp) {
  try {
    const date = new Date(timestamp);
    const now = new Date();
    const diffMinutes = Math.floor((now - date) / 1000 / 60);
    
    if (diffMinutes < 60) {
      return `reported ${diffMinutes}m ago`;
    } else if (diffMinutes < 1440) {
      const hours = Math.floor(diffMinutes / 60);
      const mins = diffMinutes % 60;
      return `reported ${hours}h ${mins}m ago`;
    } else {
      const days = Math.floor(diffMinutes / 1440);
      const hours = Math.floor((diffMinutes % 1440) / 60);
      return `reported ${days}d ${hours}h ago`;
    }
  } catch {
    return 'Unknown';
  }
}

function formatPM25(pm25) {
  return Math.round(pm25);
}

function getPM25ColorClass(category) {
  const categoryKey = category.toLowerCase().replace(/\s+/g, '-');
  return `pm25-${categoryKey}`;
}

export function GroundCard({ ground, rank }) {
  const { name, current, forecast } = ground;
  const isHazardous = current.pm25Category === 'Hazardous' || 
                      current.pm25Category === 'Very unhealthy';
  
  return (
    <div className="ground-card">
      <div className="ground-header">
        <div className="ground-rank">#{rank}</div>
        <div>
          <h3 className="ground-name">{name}</h3>
          <p className="ground-coords">
            {ground.coordinates.lat.toFixed(4)}°N, {ground.coordinates.lon.toFixed(4)}°E
          </p>
        </div>
      </div>

      <div className="current-aqi">
        <div className="pm25-display">
          <div className={`pm25-value ${getPM25ColorClass(current.pm25Category)}`}>
            {formatPM25(current.pm25)}
          </div>
          <div className="pm25-unit">PM2.5<br/>µg/m³</div>
        </div>
        
        <div className="station-info">
          <p className="pm25-category">{current.pm25Category}</p>
          <p className="station-name">{current.stationName}</p>
        </div>
      </div>

      {isHazardous && (
        <div className="hazard-warning">
          Air is hazardous right now, forecast may underestimate smog.
        </div>
      )}

      <ConfidenceBadge 
        confidence={current.confidence} 
        level={current.confidenceLevel} 
      />
      
      <p className="station-details">
        Station {current.distance.toFixed(1)} km away, {formatTimestamp(current.readingTimestamp)}
      </p>

      {forecast.bestWindow && (
        <div className="recommendation">
          <h4>Best Practice Window</h4>
          <p className="window-time">
            {new Date(forecast.bestWindow.start).toLocaleString('en-US', {
              weekday: 'short',
              hour: 'numeric',
              minute: '2-digit'
            })} - {new Date(forecast.bestWindow.end).toLocaleString('en-US', {
              hour: 'numeric',
              minute: '2-digit'
            })}
          </p>
          <p className="window-pm25">
            Expected: {formatPM25(forecast.bestWindow.avgPm25)} µg/m³
          </p>
          <p className="recommendation-text">{forecast.recommendation}</p>
          <p className="forecast-disclaimer">
            Forecast models often underestimate smog, use as a guide only.
          </p>
        </div>
      )}

      {!forecast.bestWindow && (
        <div className="recommendation">
          <p className="no-window">{forecast.recommendation}</p>
        </div>
      )}
    </div>
  );
}
