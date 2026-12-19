/**
 * API client for fetching air quality recommendations.
 */

const API_URL = import.meta.env.VITE_API_URL || '';

export async function fetchRecommendations() {
  try {
    const response = await fetch(`${API_URL}/recommendations`);
    
    if (!response.ok) {
      throw new Error(`API error: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error fetching recommendations:', error);
    
    // Load fallback data if API fails
    try {
      const fallbackResponse = await fetch('/fallback-data.json');
      const fallbackData = await fallbackResponse.json();
      return fallbackData;
    } catch (fallbackError) {
      console.error('Error loading fallback data:', fallbackError);
      throw error;
    }
  }
}
