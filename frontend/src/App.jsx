/**
 * Main application component.
 */
import { FreshnessPanel } from './components/FreshnessPanel';
import { BestChoiceCard } from './components/BestChoiceCard';
import { AirQualityMap } from './components/AirQualityMap';
import { RecommendationList } from './components/RecommendationList';
import { useAirQuality } from './hooks/useAirQuality';

function getSummaryStats(grounds) {
  if (grounds.length === 0) return null;
  
  const distances = grounds.map(g => g.current.distance);
  const minDistance = Math.min(...distances);
  const maxDistance = Math.max(...distances);
  
  return {
    count: grounds.length,
    minDistance: minDistance.toFixed(1),
    maxDistance: maxDistance.toFixed(1)
  };
}

function App() {
  const { grounds, loading, error, lastUpdated, refetch } = useAirQuality();
  const stats = getSummaryStats(grounds);

  return (
    <div className="app">
      <header className="app-header">
        <h1>Clear Air Window</h1>
        <p className="tagline">Find the best time and ground for cricket practice</p>
        {stats && (
          <p className="summary-stats">
            {stats.count} grounds, nearest stations {stats.minDistance} to {stats.maxDistance} km away
            {lastUpdated && `, data updated ${lastUpdated.toLocaleTimeString()}`}
          </p>
        )}
        <p className="ranking-note">Ranked by forecast air quality, adjusted for data confidence</p>
      </header>

      <main className="app-main">
        <FreshnessPanel />

        {loading && grounds.length === 0 && (
          <div className="loading-state">
            <p>Loading air quality data...</p>
          </div>
        )}

        {error && grounds.length === 0 && (
          <div className="error-state">
            <p>Error loading data. Using fallback dataset.</p>
            <button onClick={refetch} className="retry-button">Retry</button>
          </div>
        )}

        {grounds.length > 0 && (
          <>
            <BestChoiceCard ground={grounds[0]} />
            <AirQualityMap grounds={grounds} />
            <RecommendationList grounds={grounds} />
          </>
        )}
      </main>

      <footer className="app-footer">
        <p className="aws-services">
          Powered by AWS: Lambda • DynamoDB • EventBridge • API Gateway • S3 • SSM
        </p>
        <p className="credits">
          Data: <a href="https://openaq.org/" target="_blank" rel="noopener noreferrer">OpenAQ</a> • 
          Forecast: <a href="https://open-meteo.com/" target="_blank" rel="noopener noreferrer">Open-Meteo</a>
        </p>
      </footer>
    </div>
  );
}

export default App;
