# Clear Air Window: Project Writeup

**AWS x WeMakeDevs Winter Hackathon 2026**

## The Problem

During winter months in North India, smog and air pollution create serious health risks, particularly for outdoor activities. Cricket captains at schools and colleges face a difficult dilemma: when and where should they schedule practice sessions to minimize their team's exposure to harmful air pollution?

Existing air quality apps provide a single PM2.5 number, but they hide critical context:
- **How far away is the monitoring station?** A reading from 20 km away may not reflect conditions at your ground.
- **How old is the data?** A measurement from 6 hours ago during morning rush hour doesn't tell you about current afternoon conditions.
- **Can you trust this number?** Most apps present data with false precision, never acknowledging uncertainty.

This lack of transparency leads to poor decision-making. Captains might cancel practice based on stale data, or worse, proceed with training during hazardous conditions because they trusted an outdated reading.

## Our Solution

**Clear Air Window** solves this by prioritizing **data transparency over false precision**.

Instead of hiding uncertainty, we make it visible:

1. **Distance Transparency**: We show exactly how far away the monitoring station is from each ground
2. **Data Freshness**: We categorize readings as fresh (<1h), ageing (1-3h), or stale (>3h) with color-coded badges
3. **Confidence Scoring**: We calculate a confidence score (0-100) based on both distance and data age, so users know when to trust the readings
4. **Smart Recommendations**: We combine real-time PM2.5 data with 48-hour forecasts to recommend the best 2-hour practice window for each ground

The app ranks all grounds by air quality adjusted for confidence, helping captains make informed decisions quickly.

## How It Works

### Data Ingestion Pipeline

Every 30 minutes, an AWS Lambda function wakes up and:
1. Fetches air quality data from the OpenAQ v3 API for all configured grounds
2. Finds the nearest PM2.5 monitoring station to each ground
3. Calculates the distance using the Haversine formula
4. Retrieves the latest PM2.5 reading and timestamps
5. Computes data freshness (how many minutes old)
6. Calculates confidence score using the formula:
   - Base score: 100
   - Distance penalty: -5 points per km (capped at -50)
   - Age penalty: -0.5 points per minute (capped at -50)
7. Stores everything in DynamoDB with a 24-hour TTL for automatic cleanup

### Recommendation Engine

When a user opens the app:
1. The frontend requests recommendations from API Gateway
2. A Lambda function queries DynamoDB for the latest reading per ground
3. It fetches 48-hour PM2.5 forecasts from the Open-Meteo API
4. For each ground, it finds the best consecutive 2-hour window (excluding 10 PM - 6 AM)
5. It calculates an "adjusted score" that factors in both forecast PM2.5 and confidence
6. It ranks grounds by adjusted score and returns JSON to the frontend
7. The React app displays ranked ground cards with all relevant details

### Frontend Experience

The mobile-first React app shows:
- A data freshness legend (fresh/ageing/stale explained)
- Ground cards ranked by air quality, each showing:
  - Current PM2.5 reading with large, readable numbers
  - Station name, distance, and time since last update
  - Staleness badge (green/yellow/red)
  - Confidence badge with percentage and level (high/medium/low)
  - Best 2-hour practice window with expected PM2.5
  - Plain-language recommendation sentence

If the API fails, the app gracefully falls back to sample data so the demo never breaks.

## AWS Architecture & Services

We built this entirely on AWS using serverless technologies to stay within the free tier:

### EventBridge
Triggers the ingest Lambda every 30 minutes with a scheduled rule. No servers to manage, just configure and forget.

### Lambda (2 Functions)
- **Ingest Function** (Python 3.12): Fetches OpenAQ data, calculates metrics, stores in DynamoDB
- **API Function** (Python 3.12): Serves recommendations by querying DynamoDB and Open-Meteo

Both functions are stateless and scale automatically. We use Python for its excellent data processing libraries and readable code.

### DynamoDB (3 Tables)
- **grounds_table**: Static ground configuration (name, coordinates)
- **stations_table**: Monitoring station metadata
- **readings_table**: Time-series readings with 24-hour TTL

On-demand billing means we only pay for what we use. TTL automatically deletes old data to minimize storage costs.

### API Gateway (HTTP API)
Provides a RESTful endpoint for the frontend. HTTP API is simpler and cheaper than REST API, perfect for this use case. CORS is enabled for browser access.

### S3 Static Website Hosting
Hosts the React frontend with simple, cost-effective static website hosting. No complex deployment needed - just upload the built files.

### Systems Manager Parameter Store
Securely stores the OpenAQ API key as an encrypted string. The ingest Lambda retrieves it via IAM permissions, so no secrets ever touch the code.

## Why AWS?

We chose AWS for several reasons:

1. **Serverless Scale**: EventBridge + Lambda + DynamoDB scale automatically from zero to thousands of requests without configuration
2. **Pay-Per-Use**: No idle costs. We only pay when functions run and data is accessed
3. **Managed Services**: No servers to patch, no databases to tune, no infrastructure to maintain
4. **Free Tier**: All services used fit comfortably within AWS free tier limits
5. **Fast Development**: SAM (Serverless Application Model) lets us define all infrastructure as code and deploy with two commands
6. **Hackathon-Friendly**: We can build, deploy, and demo in hours, not days

The architecture is production-ready. After the hackathon, this could serve thousands of users with minimal operational overhead.

## Build Process

### Phase 1: Specification (2 hours)
We started by writing comprehensive requirements, design, and task documents in `.kiro/specs/`. This upfront planning prevented scope creep and kept us focused on the MVP.

### Phase 2: Business Logic (3 hours)
We built pure Python functions for distance calculation, staleness categorization, confidence scoring, and forecast window selection in `backend/shared/`. Each module has unit tests to ensure correctness.

### Phase 3: Backend (3 hours)
We wrote the SAM template defining all AWS resources, then implemented the ingest and API Lambda functions. The shared business logic modules import cleanly into both functions.

### Phase 4: Frontend (4 hours)
We scaffolded a React + Vite project, built components for ground cards and confidence badges, and styled everything mobile-first. The useAirQuality hook handles data fetching with automatic retry and fallback.

### Phase 5: Documentation (2 hours)
We documented the architecture, wrote this writeup, and created a demo script for the video. Clear docs make the project accessible to judges and future contributors.

### Phase 6: Polish (2 hours)
We ran tests, removed debug code, verified the repository structure, and made incremental git commits throughout to show authentic work progression.

**Total Development Time**: ~16 hours over one weekend.

## AI Tools Used

**Kiro IDE**: An AI-powered development environment built on VS Code. We used Kiro for:
- Scaffolding the project structure
- Writing boilerplate code (DynamoDB schemas, Lambda handlers)
- Generating unit tests with edge cases
- Catching bugs during code review
- Writing documentation and README

Kiro accelerated development without compromising code quality. We still made all architectural decisions, designed the confidence scoring algorithm, and ensured business logic correctness ourselves.

## Challenges & Solutions

### Challenge 1: OpenAQ API Rate Limits
**Problem**: Free tier has limited requests.
**Solution**: We cache data in DynamoDB and only ingest every 30 minutes (48 invocations/day), well within limits.

### Challenge 2: Stale Data from Distant Stations
**Problem**: Some grounds have no nearby stations, forcing us to use data from 15+ km away.
**Solution**: The confidence scoring system penalizes distance and age, surfacing low confidence clearly in the UI instead of pretending the data is reliable.

### Challenge 3: Demo Reliability
**Problem**: External APIs might fail during the judging demo.
**Solution**: We included a fallback sample dataset that loads automatically if the API fails, ensuring the demo always works.

### Challenge 4: Mobile Performance
**Problem**: Mobile users have slower connections.
**Solution**: We minimized dependencies (no UI libraries like Material-UI), optimized CSS bundle size, and used React with no extra state management bloat.

## What We Learned

1. **Transparency builds trust**: Showing data freshness and confidence turns a commodity air quality app into a tool captains can rely on
2. **Serverless is powerful**: We built a production-grade system in 16 hours without managing a single server
3. **Pure functions win**: Separating business logic from AWS SDK calls made testing trivial and code reusable
4. **Document early**: Writing specs before coding kept scope tight and prevented feature creep
5. **Free tier is generous**: We deployed a real system to AWS for $0 and learned hands-on how these services work

## Impact

**For Cricket Captains**: Make safer, data-driven decisions about practice schedules, reducing team exposure to hazardous air pollution.

**For the Team**: Healthier athletes with fewer respiratory issues and better performance.

**For the Community**: A template for building transparency into data-heavy applications, applicable beyond air quality to weather, traffic, public health, and more.

## Future Roadmap

If we continue development after the hackathon:

1. **Historical Trends**: Store readings beyond 24 hours to show air quality patterns over time
2. **Notifications**: SNS alerts when air quality degrades at a captain's preferred ground
3. **Multi-Sport**: Expand to other outdoor sports (football, field hockey, athletics)
4. **Custom Thresholds**: Let captains set their own PM2.5 safety limits
5. **Weather Integration**: Factor in wind, rain, and temperature to refine recommendations
6. **Community Features**: Let captains share reports and photos from practice sessions

## Conclusion

Clear Air Window demonstrates that better UX comes from honest design. Instead of hiding uncertainty, we made it visible. Instead of a single number, we provide context. Instead of blind trust, we offer informed confidence.

We're proud to have built a real, deployable system that solves a genuine problem using AWS serverless technologies—all in one weekend for a hackathon.

---

**Team**: Built with ❤️ using AWS Lambda, DynamoDB, EventBridge, API Gateway, and S3  
**Data Sources**: OpenAQ, Open-Meteo  
**AI Tools**: Kiro IDE  
**License**: MIT  
**Repository**: [GitHub Link]
