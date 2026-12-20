/**
 * Interactive map showing grounds and their nearest stations.
 */
import { useEffect, useState } from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polyline, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// Fix default marker icons
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
});

// Custom icons
const groundIcon = new L.Icon({
  iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-blue.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41]
});

const stationIcon = new L.Icon({
  iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41]
});

function FitBounds({ grounds }) {
  const map = useMap();
  
  useEffect(() => {
    if (grounds.length > 0) {
      const bounds = grounds.map(g => [g.coordinates.lat, g.coordinates.lon]);
      map.fitBounds(bounds, { padding: [50, 50], maxZoom: 11 });
    }
  }, [grounds, map]);
  
  return null;
}

function formatAge(dataAgeMinutes) {
  if (dataAgeMinutes < 60) {
    return `${dataAgeMinutes}m`;
  } else {
    const hours = Math.floor(dataAgeMinutes / 60);
    const mins = dataAgeMinutes % 60;
    return `${hours}h ${mins}m`;
  }
}

export function AirQualityMap({ grounds }) {
  const [mapError, setMapError] = useState(false);
  
  if (mapError) {
    return (
      <div className="map-error">
        <p>Map failed to load. Continuing without map visualization.</p>
      </div>
    );
  }
  
  if (grounds.length === 0) return null;
  
  // Calculate center
  const center = grounds.length > 0 
    ? [grounds[0].coordinates.lat, grounds[0].coordinates.lon]
    : [28.6139, 77.2090]; // Delhi default
  
  try {
    return (
      <div className="air-quality-map">
        <h3 className="map-title">Ground & Station Locations</h3>
        <MapContainer
          center={center}
          zoom={10}
          style={{ height: '400px', width: '100%', borderRadius: '12px' }}
          scrollWheelZoom={false}
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          <FitBounds grounds={grounds} />
          
          {grounds.map((ground) => {
            const { coordinates, current, name } = ground;
            const hasStationCoords = current.stationCoordinates?.lat && current.stationCoordinates?.lon;
            
            return (
              <div key={ground.groundId}>
                {/* Ground marker */}
                <Marker 
                  position={[coordinates.lat, coordinates.lon]} 
                  icon={groundIcon}
                >
                  <Popup>
                    <strong>{name}</strong><br/>
                    PM2.5: {Math.round(current.pm25)} µg/m³<br/>
                    <em>{current.pm25Category}</em>
                  </Popup>
                </Marker>
                
                {/* Station marker */}
                {hasStationCoords && (
                  <>
                    <Marker 
                      position={[current.stationCoordinates.lat, current.stationCoordinates.lon]} 
                      icon={stationIcon}
                    >
                      <Popup>
                        <strong>{current.stationName}</strong><br/>
                        PM2.5: {Math.round(current.pm25)} µg/m³<br/>
                        Updated: {formatAge(current.dataAge)} ago
                      </Popup>
                    </Marker>
                    
                    {/* Line connecting ground and station */}
                    <Polyline
                      positions={[
                        [coordinates.lat, coordinates.lon],
                        [current.stationCoordinates.lat, current.stationCoordinates.lon]
                      ]}
                      color="#6366f1"
                      weight={2}
                      opacity={0.6}
                      dashArray="5, 10"
                    >
                      <Popup>
                        {current.distance.toFixed(1)} km, {formatAge(current.dataAge)}
                      </Popup>
                    </Polyline>
                  </>
                )}
              </div>
            );
          })}
        </MapContainer>
        <div className="map-legend">
          <div className="legend-item">
            <span className="legend-marker ground-marker"></span> Cricket Grounds
          </div>
          <div className="legend-item">
            <span className="legend-marker station-marker"></span> Air Quality Stations
          </div>
          <div className="legend-item">
            <span className="legend-line"></span> Distance & Data Age
          </div>
        </div>
      </div>
    );
  } catch (error) {
    console.error('Map error:', error);
    setMapError(true);
    return null;
  }
}
