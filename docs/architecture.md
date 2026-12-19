# Architecture: Clear Air Window

## System Overview

Clear Air Window is a serverless web application that helps cricket captains make informed decisions about practice scheduling based on real-time air quality data with transparent confidence scoring.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        User's Browser                            │
│                   (React + Vite Frontend)                        │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │ HTTPS
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                     AWS Amplify Hosting                          │
│                  (Static Site + CDN)                             │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │ GET /recommendations
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                   API Gateway (HTTP API)                         │
│                        CORS Enabled                              │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │ Invoke
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│              Lambda: API Function (Python 3.12)                  │
│  - Query DynamoDB for latest readings                            │
│  - Fetch Open-Meteo forecast for each ground                     │
│  - Calculate best 2-hour practice window                         │
│  - Rank grounds by adjusted score (PM2.5 × confidence)          │
│  - Return JSON response                                          │
└─────────┬───────────────────────────────────────────────────────┘
          │
          │ Query
          ▼
┌─────────────────────────────────────────────────────────────────┐
│                      DynamoDB Tables                             │
│  ┌────────────────┐  ┌────────────────┐  ┌──────────────────┐  │
│  │ grounds_table  │  │ stations_table │  │ readings_table   │  │
│  │                │  │                │  │                  │  │
│  │ PK: groundId   │  │ PK: stationId  │  │ PK: groundId     │  │
│  │ - name         │  │ - name         │  │ SK: timestamp    │  │
│  │ - latitude     │  │ - coordinates  │  │ - pm25           │  │
│  │ - longitude    │  │ - lastSeen     │  │ - confidence     │  │
│  │                │  │                │  │ - staleness      │  │
│  │                │  │                │  │ TTL: expiresAt   │  │
│  └────────────────┘  └────────────────┘  └──────────────────┘  │
└───────────▲───────────────────────────────────────────────────┘
            │
            │ Write
            │
┌───────────┴─────────────────────────────────────────────────────┐
│          Lambda: Ingest Function (Python 3.12)                   │
│  - Read grounds from grounds_table                               │
│  - Query OpenAQ API for nearby PM2.5 stations                    │
│  - Find nearest station per ground                               │
│  - Fetch latest PM2.5 reading                                    │
│  - Calculate distance, staleness, confidence                     │
│  - Store reading in readings_table with 24h TTL                  │
└───────────▲─────────────────────────────────────────────────────┘
            │
            │ Trigger every 30 min
            │
┌───────────┴─────────────────────────────────────────────────────┐
│              EventBridge Scheduled Rule                          │
│                 rate(30 minutes)                                 │
└─────────────────────────────────────────────────────────────────┘

External APIs:
  ┌──────────────────┐          ┌──────────────────┐
  │   OpenAQ v3 API  │          │  Open-Meteo API  │
  │  (stations +     │          │  (48h PM2.5      │
  │   PM2.5 data)    │          │   forecast)      │
  └──────────────────┘          └──────────────────┘
           ▲                              ▲
           │                              │
        Ingest Lambda              API Lambda

Secrets Management:
┌─────────────────────────────────────────────────────────────────┐
│          SSM Parameter Store                                     │
│  /clearairwindow/openaq-api-key (SecureString)                  │
└─────────────────────────────────────────────────────────────────┘
           ▲
           │ GetParameter (IAM permission)
           │
        Ingest Lambda
```

## Data Flow

### Ingestion Flow (Every 30 minutes)

1. **EventBridge** triggers ingest Lambda function
2. **Ingest Lambda**:
   - Reads all grounds from `grounds_table`
   - For each ground:
     - Queries OpenAQ API for nearby PM2.5 monitoring stations (50 km radius)
     - Calculates distance to each station using Haversine formula
     - Identifies nearest station
     - Fetches latest PM2.5 reading from that station
     - Calculates data age (minutes since reading)
     - Categorizes staleness: fresh (<1h), ageing (1-3h), stale (>3h)
     - Calculates confidence score (0-100) based on distance and age
     - Stores reading in `readings_table` with 24-hour TTL
     - Updates `stations_table` with station metadata
3. **DynamoDB** automatically expires old readings after 24 hours via TTL

### API Request Flow (On-demand)

1. **User** opens web app in browser
2. **Frontend** sends GET request to `/recommendations`
3. **API Gateway** routes request to API Lambda
4. **API Lambda**:
   - Queries `grounds_table` for all grounds
   - For each ground:
     - Gets latest reading from `readings_table` (most recent by timestamp)
     - Queries Open-Meteo API for 48-hour PM2.5 forecast
     - Parses forecast data into hourly readings
     - Finds best consecutive 2-hour window (excluding 10 PM - 6 AM)
     - Calculates adjusted score: `avg_pm25 × (1 + (100 - confidence) / 100)`
     - Generates plain-language recommendation sentence
   - Sorts grounds by adjusted score (ascending, lower is better)
   - Returns JSON with ranked recommendations
5. **API Gateway** adds CORS headers and returns to frontend
6. **Frontend** displays ground cards ranked by air quality

## DynamoDB Schema

### grounds_table

```json
{
  "groundId": "feroz-shah-kotla",           // Partition Key
  "name": "Arun Jaitley Stadium",
  "latitude": 28.6358,                      // Decimal
  "longitude": 77.2424                      // Decimal
}
```

### stations_table

```json
{
  "stationId": "12345",                     // Partition Key (from OpenAQ)
  "name": "ITO Monitoring Station",
  "latitude": 28.6350,                      // Decimal
  "longitude": 77.2430,                     // Decimal
  "lastSeen": "2026-12-19T14:30:00Z"
}
```

### readings_table

```json
{
  "groundId": "feroz-shah-kotla",           // Partition Key
  "timestamp": "2026-12-19T14:30:00Z",      // Sort Key (ISO 8601)
  "stationId": "12345",
  "stationName": "ITO Monitoring Station",
  "distance": 2.3,                          // Decimal (km)
  "pm25": 85.5,                             // Decimal (µg/m³)
  "dataAge": 15,                            // Number (minutes)
  "staleness": "fresh",                     // String (fresh/ageing/stale)
  "confidence": 87.5,                       // Decimal (0-100)
  "expiresAt": 1735123800                   // Number (Unix epoch for TTL)
}
```

## API Contract

### GET /recommendations

**Request**: No parameters

**Response** (200 OK):
```json
{
  "grounds": [
    {
      "groundId": "string",
      "name": "string",
      "coordinates": {
        "lat": number,
        "lon": number
      },
      "current": {
        "pm25": number,
        "stationName": "string",
        "distance": number,
        "timestamp": "ISO 8601 string",
        "dataAge": number,
        "staleness": "fresh" | "ageing" | "stale",
        "confidence": number,
        "confidenceLevel": "high" | "medium" | "low"
      },
      "forecast": {
        "bestWindow": {
          "start": "ISO 8601 string",
          "end": "ISO 8601 string",
          "avgPm25": number
        } | null,
        "recommendation": "string"
      },
      "adjustedScore": number
    }
  ],
  "metadata": {
    "timestamp": "ISO 8601 string",
    "groundCount": number
  }
}
```

**Error Response** (500):
```json
{
  "error": "Internal server error"
}
```

## AWS Services Breakdown

### EventBridge
- **Purpose**: Scheduled trigger for data ingestion
- **Configuration**: Rate expression `rate(30 minutes)`
- **Cost**: Free tier covers scheduled rules

### Lambda (Ingest Function)
- **Runtime**: Python 3.12
- **Memory**: 256 MB
- **Timeout**: 300 seconds (5 minutes)
- **Triggers**: EventBridge scheduled rule
- **Environment Variables**: Table names, SSM parameter name
- **Permissions**: DynamoDB read/write, SSM GetParameter

### Lambda (API Function)
- **Runtime**: Python 3.12
- **Memory**: 256 MB
- **Timeout**: 30 seconds
- **Triggers**: API Gateway HTTP API
- **Environment Variables**: Table names
- **Permissions**: DynamoDB read-only

### DynamoDB
- **Billing Mode**: On-demand (pay per request)
- **Tables**: 3 (grounds, stations, readings)
- **Features**: TTL enabled on readings_table
- **Estimated Cost**: Well within free tier (25 GB storage, 200M requests/month)

### API Gateway
- **Type**: HTTP API (simpler, cheaper than REST API)
- **Stage**: dev (or prod)
- **CORS**: Enabled for all origins
- **Throttling**: Default (10,000 requests/second)
- **Cost**: Free tier covers 1M requests/month

### Amplify Hosting
- **Purpose**: Host React frontend with global CDN
- **Source**: GitHub repository (continuous deployment)
- **Features**: HTTPS, custom domain support
- **Alternative**: S3 + CloudFront (more cost-effective long-term)

### Systems Manager Parameter Store
- **Purpose**: Secure storage for OpenAQ API key
- **Type**: SecureString (encrypted with KMS)
- **Access**: IAM permission on ingest Lambda

## Security

### IAM Roles
- **Ingest Lambda Role**:
  - `dynamodb:GetItem`, `dynamodb:PutItem`, `dynamodb:Scan` on all tables
  - `ssm:GetParameter` on `/clearairwindow/openaq-api-key`
  - `logs:CreateLogGroup`, `logs:CreateLogStream`, `logs:PutLogEvents`

- **API Lambda Role**:
  - `dynamodb:GetItem`, `dynamodb:Query`, `dynamodb:Scan` on grounds and readings tables
  - `logs:CreateLogGroup`, `logs:CreateLogStream`, `logs:PutLogEvents`

### Network Security
- All communication over HTTPS
- No VPC configuration needed (serverless, public endpoints)
- API Gateway CORS restricts origin in production

### Secrets Management
- OpenAQ API key stored in SSM Parameter Store (encrypted)
- Never committed to repository
- Accessed via IAM role, not hardcoded

## Monitoring & Observability

### CloudWatch Logs
- Lambda function logs (ingest and API)
- Log retention: 7 days (reduce costs)
- Structured logging with JSON format

### CloudWatch Metrics (Auto-generated)
- Lambda invocations, duration, errors, throttles
- DynamoDB consumed capacity, throttled requests
- API Gateway request count, 4xx/5xx errors, latency

### Recommended Alarms (Optional)
- Lambda error rate > 5%
- API Gateway 5xx rate > 1%
- DynamoDB throttled requests > 0

## Scalability

### Current Capacity
- **Ingestion**: 5 grounds × 48 invocations/day = 240 Lambda invocations/day
- **API**: Expect <1,000 requests/day for MVP
- **DynamoDB**: <1,000 reads/day, <250 writes/day

### Scale Potential
- Lambda: Scales automatically, can handle thousands of concurrent requests
- DynamoDB: On-demand billing scales automatically
- API Gateway: Can handle 10,000 requests/second by default

### Bottlenecks
- OpenAQ API rate limit (assume 1,000 requests/day on free tier)
- Open-Meteo API rate limit (10,000 requests/day, no key required)
- For >100 grounds, batch ingest function into chunks to avoid timeout

## Deployment

### Prerequisites
1. AWS CLI configured with credentials
2. AWS SAM CLI installed
3. OpenAQ API key stored in SSM: `/clearairwindow/openaq-api-key`

### Deploy Backend
```bash
sam build
sam deploy --guided
```

### Seed Grounds Data
```bash
# Script to populate grounds_table from config/grounds.json
aws dynamodb batch-write-item --request-items file://seed-data.json
```

### Deploy Frontend
1. Build: `npm run build`
2. Connect GitHub repo to Amplify
3. Configure build settings (Vite)
4. Set environment variable: `VITE_API_URL` (from SAM output)
5. Deploy automatically on push to main

## Cost Estimate (Monthly)

Assuming 5 grounds, 1,000 API requests/day, 240 ingest invocations/day:

| Service | Usage | Cost |
|---------|-------|------|
| Lambda | ~7,500 invocations/month | $0 (free tier) |
| DynamoDB | ~30,000 reads, ~7,500 writes | $0 (free tier) |
| API Gateway | ~30,000 requests | $0 (free tier) |
| Amplify | Standard hosting | $0 (free tier) |
| SSM Parameter Store | 1 parameter | $0 (free tier) |
| **Total** | | **$0.00** |

After free tier exhaustion (12 months):
- Lambda: ~$0.20/month
- DynamoDB: ~$1.50/month
- API Gateway: ~$0.10/month
- Amplify: ~$0.15/month
- **Total: ~$2.00/month**

## Future Improvements

1. **Caching**: Add ElastiCache or DynamoDB DAX for API responses
2. **WebSocket**: Real-time updates instead of polling
3. **Historical Data**: Track trends over time (store readings beyond 24h)
4. **Notifications**: SNS + Lambda for alerts when air quality degrades
5. **Multi-Region**: Deploy to multiple AWS regions for lower latency
6. **Custom Domain**: Route53 + ACM certificate for branded domain
7. **Analytics**: CloudWatch Insights or external service (Mixpanel, Amplitude)
