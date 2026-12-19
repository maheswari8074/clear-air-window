# Design: Clear Air Window

## Architecture Overview

### System Components
```
┌─────────────────┐
│  EventBridge    │ (every 30 min)
│  Scheduled Rule │
└────────┬────────┘
         │
         v
┌─────────────────┐      ┌──────────────┐
│  Lambda: Ingest │─────>│  DynamoDB    │
│  (Python 3.12)  │      │  - grounds   │
└─────────────────┘      │  - stations  │
         │               │  - readings  │
         │               └──────────────┘
         v                       ^
   OpenAQ v3 API                 │
                                 │
┌─────────────────┐              │
│   Frontend      │              │
│  (React+Vite)   │              │
│  on Amplify     │              │
└────────┬────────┘              │
         │                       │
         v                       │
┌─────────────────┐              │
│  API Gateway    │              │
│  (HTTP API)     │              │
└────────┬────────┘              │
         │                       │
         v                       │
┌─────────────────┐              │
│  Lambda: API    │──────────────┘
│  (Python 3.12)  │
└─────────────────┘
         │
         v
   Open-Meteo API
```

## Technology Decisions

### Backend Language: Python 3.12
**Rationale**: 
- Native support for scientific calculations (distance, scoring)
- Excellent AWS SDK (boto3)
- Fast development for hackathon timeline
- Good for data processing workloads

### Frontend: React 18 + Vite
**Rationale**:
- Fast development with hot reload
- Excellent mobile support
- Minimal bundle size with Vite
- Rich component ecosystem

### Database: DynamoDB
**Rationale**:
- Serverless, scales automatically
- On-demand billing fits free tier
- TTL for automatic data cleanup
- Low latency for API queries

## Data Model

### DynamoDB Tables

#### grounds_table
```
PK: groundId (string, UUID)
Attributes:
- name (string)
- latitude (number)
- longitude (number)
- createdAt (string, ISO timestamp)
```

#### stations_table
```
PK: stationId (string, from OpenAQ)
Attributes:
- name (string)
- latitude (number)
- longitude (number)
- lastSeen (string, ISO timestamp)
```

#### readings_table
```
PK: groundId (string)
SK: timestamp (string, ISO timestamp, sortable)
Attributes:
- stationId (string)
- stationName (string)
- distance (number, km)
- pm25 (number, µg/m³)
- dataAge (number, minutes)
- staleness (string: "fresh" | "ageing" | "stale")
- confidence (number, 0-100)
TTL: expiresAt (number, epoch seconds, +24h from timestamp)
```

## Business Logic Design

### Module: distance.py
```python
def haversine_distance(lat1, lon1, lat2, lon2) -> float:
    """Calculate distance in km between two coordinates using Haversine formula"""
    # Returns distance in kilometers
```

### Module: staleness.py
```python
def categorize_staleness(data_age_minutes: int) -> str:
    """Categorize data age into fresh/ageing/stale"""
    # fresh: < 60 min
    # ageing: 60-180 min
    # stale: > 180 min
    
def get_staleness_color(staleness: str) -> str:
    """Return color code for UI"""
    # fresh: green, ageing: yellow, stale: red
```

### Module: confidence.py
```python
def calculate_confidence(distance_km: float, data_age_minutes: int) -> float:
    """Calculate confidence score (0-100) based on distance and data age"""
    # Base score: 100
    # Distance penalty: -5 points per km (capped at -50)
    # Age penalty: -0.5 points per minute (capped at -50)
    # Return max(0, min(100, score))
    
def get_confidence_level(confidence: float) -> str:
    """Return confidence level label"""
    # high: >= 70, medium: 40-69, low: < 40
```

### Module: forecast.py
```python
def parse_forecast(forecast_data: dict, ground_coords: tuple) -> list:
    """Parse Open-Meteo forecast response"""
    # Extract hourly PM2.5 values and timestamps
    
def find_best_window(forecast_hours: list, exclude_dark: bool = True) -> dict:
    """Find best 2-hour practice window"""
    # Exclude 10 PM - 6 AM
    # Find consecutive 2 hours with lowest average PM2.5
    # Return: start_time, end_time, avg_pm25
    
def generate_recommendation(ground_name: str, window: dict, confidence: float) -> str:
    """Generate plain-language recommendation sentence"""
    # Example: "Main Ground shows good air quality tomorrow 8-10 AM (high confidence)"
```

## API Design

### Lambda Ingest Function
**Trigger**: EventBridge scheduled rule (every 30 min)
**Process**:
1. Read grounds from DynamoDB grounds_table
2. For each ground:
   - Query OpenAQ v3 `/locations` with radius search
   - Find nearest station
   - Query latest PM2.5 reading
   - Calculate distance, staleness, confidence
   - Write to readings_table
3. Update stations_table if new stations found
4. Log summary (grounds processed, readings stored)

**Error handling**:
- Retry failed OpenAQ requests (max 3 attempts)
- Log failures but continue processing other grounds
- Return success count and failure count

### Lambda API Function
**Endpoint**: GET /recommendations
**Query params**: None (returns all grounds)
**Process**:
1. Read grounds from grounds_table
2. For each ground:
   - Get latest reading from readings_table
   - Query Open-Meteo forecast API
   - Find best 2-hour window
   - Calculate adjusted score (forecast × confidence)
3. Rank grounds by adjusted score (ascending PM2.5)
4. Generate recommendations
5. Return JSON response

**Response schema**:
```json
{
  "grounds": [
    {
      "groundId": "uuid",
      "name": "Main Ground",
      "coordinates": {"lat": 28.6139, "lon": 77.2090},
      "current": {
        "pm25": 85.3,
        "stationName": "ITO Monitoring Station",
        "distance": 2.4,
        "timestamp": "2026-12-19T10:30:00Z",
        "dataAge": 15,
        "staleness": "fresh",
        "confidence": 88,
        "confidenceLevel": "high"
      },
      "forecast": {
        "bestWindow": {
          "start": "2026-12-20T08:00:00Z",
          "end": "2026-12-20T10:00:00Z",
          "avgPm25": 65.2
        },
        "recommendation": "Main Ground shows good air quality tomorrow 8-10 AM (high confidence)"
      }
    }
  ],
  "metadata": {
    "timestamp": "2026-12-19T10:35:00Z",
    "groundCount": 3
  }
}
```

**Error handling**:
- Return 500 with error message if DynamoDB fails
- Return partial results if Open-Meteo fails (with warning)
- Return 200 with empty grounds array if no data exists

### API Gateway Configuration
- Type: HTTP API (simpler, cheaper than REST API)
- CORS: Allow all origins (public app)
- Throttling: 100 requests/second (well within free tier)
- Stage: $default (no stage names needed)

## Frontend Design

### Component Hierarchy
```
App
├── Header
│   └── Title + Last Updated
├── FreshnessPanel
│   └── Legend (Fresh/Ageing/Stale)
├── RecommendationList
│   └── GroundCard (repeating)
│       ├── GroundHeader (name, coordinates)
│       ├── CurrentAQI
│       │   ├── PM2.5 value
│       │   ├── Station info (name, distance)
│       │   └── StalenessBadge
│       ├── ConfidenceBadge (high/medium/low %)
│       └── Recommendation (window + sentence)
└── Footer
    └── AWS Services + About link
```

### State Management
```javascript
// useAirQuality.js custom hook
const useAirQuality = () => {
  const [grounds, setGrounds] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [lastUpdated, setLastUpdated] = useState(null);
  
  // Fetch from API Gateway on mount and every 5 minutes
  // Handle errors with fallback to sample data
  // Return { grounds, loading, error, lastUpdated, refetch }
}
```

### Styling Approach
- CSS custom properties for theming
- Mobile-first media queries
- Flexbox/Grid for layout
- Minimal external dependencies (no UI library)

### Color Scheme
- Fresh: #10b981 (green)
- Ageing: #f59e0b (yellow)
- Stale: #ef4444 (red)
- High confidence: #3b82f6 (blue)
- Medium confidence: #f59e0b (yellow)
- Low confidence: #ef4444 (red)
- Background: #f9fafb (light gray)
- Text: #111827 (dark gray)

## Deployment Strategy

### SAM Template Structure
```yaml
Resources:
  # DynamoDB Tables
  GroundsTable: { Type: AWS::DynamoDB::Table }
  StationsTable: { Type: AWS::DynamoDB::Table }
  ReadingsTable: { Type: AWS::DynamoDB::Table, TTL enabled }
  
  # Lambda Functions
  IngestFunction: { Type: AWS::Serverless::Function, Python 3.12 }
  ApiFunction: { Type: AWS::Serverless::Function, Python 3.12 }
  
  # API Gateway
  HttpApi: { Type: AWS::Serverless::HttpApi, CORS enabled }
  
  # EventBridge
  IngestSchedule: { Type: AWS::Events::Rule, cron every 30 min }
  
  # IAM
  LambdaExecutionRole: { DynamoDB access, SSM read, CloudWatch logs }
```

### Deployment Steps
1. `sam build` - Build Lambda packages
2. `sam deploy --guided` - First-time deployment with parameter prompts
3. Manual: Create SSM parameter for OpenAQ API key
4. Manual: Seed grounds_table with initial grounds from config/grounds.json
5. Manual: Deploy frontend to Amplify (connect GitHub repo)

### Environment Variables
Lambda functions:
- `GROUNDS_TABLE_NAME` (from SAM template)
- `STATIONS_TABLE_NAME` (from SAM template)
- `READINGS_TABLE_NAME` (from SAM template)
- `OPENAQ_API_KEY_PARAM` (SSM parameter name)

Frontend:
- `VITE_API_URL` (API Gateway endpoint, from SAM output)

## Testing Strategy

### Unit Tests (Python)
- `test_distance.py`: Test haversine calculation with known coordinates
- `test_staleness.py`: Test categorization boundaries (59 min, 60 min, 180 min, 181 min)
- `test_confidence.py`: Test scoring formula with edge cases (0 km/0 min, 50 km/360 min)
- `test_forecast.py`: Test window selection, dark hour exclusion

### Manual Testing
- Deploy to AWS and verify EventBridge triggers Lambda
- Check DynamoDB for ingested readings
- Call API Gateway endpoint and verify response format
- Load frontend and verify UI displays correctly
- Test mobile responsive design (Chrome DevTools)
- Test error states (disable Lambda, check fallback data)

## Monitoring & Debugging

### CloudWatch Logs
- Lambda ingest: Log ground count, OpenAQ responses, write success/failure
- Lambda api: Log request count, DynamoDB query time, Open-Meteo response time
- Set log retention to 7 days (reduce costs)

### Metrics to Watch
- Lambda invocation count (should be ~48/day for ingest)
- Lambda errors (should be 0)
- DynamoDB consumed capacity (should be minimal)
- API Gateway 4xx/5xx errors (should be 0)

## Open Questions & Decisions
1. **OpenAQ radius search**: Start with 50 km, adjust if too few/many stations
2. **Ground seeding**: Manual seed vs. Lambda init function? → Manual for simplicity
3. **Amplify vs. S3+CloudFront**: Amplify easier for hackathon, S3 cheaper long-term → Pick Amplify
4. **Sample ground locations**: Use Delhi NCR cricket grounds (India Gate, Jawaharlal Nehru Stadium, etc.)
