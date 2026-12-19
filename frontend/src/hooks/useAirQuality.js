/**
 * Custom hook for fetching and managing air quality data.
 */
import { useState, useEffect, useCallback } from 'react';
import { fetchRecommendations } from '../lib/api';

const REFRESH_INTERVAL_MS = 5 * 60 * 1000; // 5 minutes

export function useAirQuality() {
  const [grounds, setGrounds] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [lastUpdated, setLastUpdated] = useState(null);

  const refetch = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      
      const data = await fetchRecommendations();
      
      setGrounds(data.grounds || []);
      setLastUpdated(new Date());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    // Initial fetch
    refetch();

    // Set up periodic refresh
    const interval = setInterval(refetch, REFRESH_INTERVAL_MS);

    return () => clearInterval(interval);
  }, [refetch]);

  return { grounds, loading, error, lastUpdated, refetch };
}
