/**
 * Visual badge for confidence level.
 */

export function ConfidenceBadge({ confidence, level }) {
  return (
    <div className="confidence-container">
      <div className={`confidence-badge confidence-${level}`}>
        <span className="confidence-label">{level}</span>
        <span className="confidence-value">{Math.round(confidence)}%</span>
      </div>
    </div>
  );
}
