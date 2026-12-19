# Requirements: Clear Air Window

## Overview
A mobile-first web app that helps cricket captains choose the best practice ground and time window based on real-time air quality data and 48-hour forecasts, with transparent confidence scoring.

## Functional Requirements

### FR1: Ground Configuration
- **FR1.1**: System reads ground definitions from `config/grounds.json`
- **FR1.2**: Each ground includes: name (string), latitude (float), longitude (float)
- **FR1.3**: Support 3-10 grounds per deployment

### FR2: Real-time Air Quality Monitoring
- **FR2.1**: For each ground, query OpenAQ v3 API for PM2.5 monitoring stations within reasonable radius
- **FR2.2**: Identify the nearest station to each ground
- **FR2.3**: Display station name, distance in km, latest PM2.5 reading (µg/m³), and timestamp
- **FR2.4**: Categorize data freshness:
  - Fresh: <1 hour old (green badge)
  - Ageing: 1-3 hours old (yellow badge)
  - Stale: >3 hours old (red badge)
- **FR2.5**: Handle cases where no stations exist within reasonable range

### FR3: Confidence Scoring
- **FR3.1**: Calculate confidence score (0-100) based on:
  - Station distance (closer = higher confidence)
  - Data age (fresher = higher confidence)
- **FR3.2**: Display confidence as percentage and visual indicator (high/medium/low)
- **FR3.3**: Show plain-language explanation of confidence level

### FR4: Air Quality Forecast
- **FR4.1**: Query Open-Meteo Air Quality API for hourly PM2.5/AQI forecast at each ground's coordinates
- **FR4.2**: Retrieve 48 hours of forecast data
- **FR4.3**: Identify best 2-hour practice window per ground
- **FR4.4**: Exclude dark hours (before 6 AM, after 7 PM)
- **FR4.5**: Consider both forecast air quality and current confidence score

### FR5: Recommendation Engine
- **FR5.1**: Rank grounds by adjusted air quality score (forecast × confidence)
- **FR5.2**: For each ground, generate one plain-sentence recommendation
- **FR5.3**: Display recommended practice window with start time and duration
- **FR5.4**: Update rankings when confidence changes

### FR6: User Interface
- **FR6.1**: Mobile-first responsive design (320px - 1920px viewport)
- **FR6.2**: Display all grounds with current AQI, confidence, and recommendation
- **FR6.3**: Prominent data freshness panel
- **FR6.4**: Visual confidence badges (high/medium/low)
- **FR6.5**: Fast initial load (<3s on 3G)
- **FR6.6**: No authentication required
- **FR6.7**: Footer or /about page listing AWS services used

### FR7: Error Handling & Resilience
- **FR7.1**: Graceful degradation if OpenAQ API fails
- **FR7.2**: Graceful degradation if Open-Meteo API fails
- **FR7.3**: Clear error messages in UI (no crashes)
- **FR7.4**: Fallback sample dataset for demo purposes (clearly labeled)
- **FR7.5**: Handle empty station results with informative message

## Non-Functional Requirements

### NFR1: AWS Architecture
- **NFR1.1**: EventBridge scheduled rule triggers Lambda ingest function every 30 minutes
- **NFR1.2**: Lambda ingest function fetches OpenAQ data and writes to DynamoDB
- **NFR1.3**: DynamoDB stores grounds, stations, and latest readings with TTL on old readings
- **NFR1.4**: API Gateway HTTP API exposes GET endpoint for recommendations
- **NFR1.5**: Lambda api function queries DynamoDB and returns ranked recommendations
- **NFR1.6**: Frontend hosted on AWS Amplify Hosting (or S3 + CloudFront)
- **NFR1.7**: OpenAQ API key stored in SSM Parameter Store
- **NFR1.8**: Infrastructure defined in AWS SAM template (template.yaml)

### NFR2: Performance
- **NFR2.1**: API response time <2s for recommendation endpoint
- **NFR2.2**: Frontend initial load <3s on 3G
- **NFR2.3**: Lambda cold start <1s
- **NFR2.4**: DynamoDB queries <500ms

### NFR3: Cost
- **NFR3.1**: Stay within AWS free tier limits
- **NFR3.2**: DynamoDB on-demand billing (<25 GB, <200M requests/month)
- **NFR3.3**: Lambda <1M requests/month
- **NFR3.4**: API Gateway <1M requests/month

### NFR4: Security
- **NFR4.1**: No secrets committed to repository
- **NFR4.2**: API keys stored in SSM Parameter Store
- **NFR4.3**: HTTPS only for frontend and API
- **NFR4.4**: IAM roles with least-privilege access

### NFR5: Code Quality
- **NFR5.1**: All shared business logic has unit tests
- **NFR5.2**: Test coverage for distance, staleness, confidence, forecast logic
- **NFR5.3**: Tests pass before deployment
- **NFR5.4**: No dead code, commented blocks, or debug logs
- **NFR5.5**: Conventional commit messages
- **NFR5.6**: Pinned dependency versions with lockfile

### NFR6: Documentation
- **NFR6.1**: README with setup and deploy steps
- **NFR6.2**: Architecture diagram showing AWS services and data flow
- **NFR6.3**: Writeup document explaining problem, build, AWS usage, AI tools
- **NFR6.4**: Demo script for 3-minute video
- **NFR6.5**: All documentation clear and concise

### NFR7: Demo-ability
- **NFR7.1**: Visible data freshness indicators in UI
- **NFR7.2**: Confidence scoring prominently displayed
- **NFR7.3**: AWS services listed in UI
- **NFR7.4**: Sample dataset available for offline demo
- **NFR7.5**: Deployable via `sam build && sam deploy --guided`

## Success Criteria
1. ✅ App loads on mobile and desktop browsers
2. ✅ Shows real-time air quality for multiple grounds
3. ✅ Displays data freshness and confidence scores
4. ✅ Recommends best practice window per ground
5. ✅ All AWS services deployed and functional
6. ✅ Unit tests pass
7. ✅ Documentation complete
8. ✅ Demo video script ready
9. ✅ No secrets in repository
10. ✅ Within AWS free tier

## Out of Scope
- Historical air quality trends
- User authentication or accounts
- Push notifications
- Multi-sport support
- Mobile native apps (iOS/Android)
- Real-time WebSocket updates
- Advanced analytics or ML predictions
