/**
 * List of ground cards ranked by air quality.
 */
import { GroundCard } from './GroundCard';

export function RecommendationList({ grounds }) {
  if (grounds.length === 0) {
    return (
      <div className="empty-state">
        <p>No ground data available. Check back soon!</p>
      </div>
    );
  }

  return (
    <div className="recommendation-list">
      {grounds.map((ground, index) => (
        <GroundCard 
          key={ground.groundId} 
          ground={ground} 
          rank={index + 1}
        />
      ))}
    </div>
  );
}
