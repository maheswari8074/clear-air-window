/**
 * Best choice card showing the top recommendation.
 */
import { ConfidenceBadge } from './ConfidenceBadge';

function formatPM25(pm25) {
  return Math.round(pm25);
}

export function BestChoiceCard({ ground }) {
  if (!ground) return null;

  const { name, current, forecast } = ground;

  return (
    <div className="best-choice-card">
      <div className="best-choice-header">
        <span className="best-choice-label">Best Choice Right Now</span>
      </div>
      
      <h2 className="best-choice-name">{name}</h2>
      
      {forecast.bestWindow && (
        <div className="best-choice-window">
          <p className="best-choice-time">
            {new Date(forecast.bestWindow.start).toLocaleString('en-US', {
              weekday: 'short',
              month: 'short',
              day: 'numeric',
              hour: 'numeric',
              minute: '2-digit'
            })} - {new Date(forecast.bestWindow.end).toLocaleString('en-US', {
              hour: 'numeric',
              minute: '2-digit'
            })}
          </p>
          <p className="best-choice-pm25">
            Expected: <span className={`pm25-colored pm25-${current.pm25Category.toLowerCase().replace(/\s+/g, '-')}`}>
              {formatPM25(forecast.bestWindow.avgPm25)}
            </span> µg/m³ ({current.pm25Category})
          </p>
        </div>
      )}
      
      <div className="best-choice-confidence">
        <ConfidenceBadge 
          confidence={current.confidence} 
          level={current.confidenceLevel} 
        />
      </div>
    </div>
  );
}
