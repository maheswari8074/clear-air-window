---
inclusion: always
---

# Technical Constraints & Standards

## AWS Architecture (Hackathon Submission Requirement)

### Services Used
- **EventBridge**: Scheduled rule every 30 min to trigger data ingestion
- **Lambda**: Two functions (ingest, api) in Python 3.12 or Node 20 (pick one, stay consistent)
- **DynamoDB**: Tables for grounds, stations, latest readings (on-demand billing, TTL on old readings)
- **API Gateway**: HTTP API for frontend to query recommendations
- **Amplify Hosting** (or S3 + CloudFront): Frontend static hosting
- **SSM Parameter Store**: Store OpenAQ API key securely
- **SAM (Serverless Application Model)**: Infrastructure as code in template.yaml

### Free Tier Compliance
- DynamoDB: on-demand billing, stays well under 25 GB and 200M requests/month
- Lambda: 1M free requests/month, we'll use ~1,440/month (30 min schedule)
- API Gateway: 1M free requests/month
- Stay within limits, no surprise charges

### Security & Secrets
- **Never commit**: API keys, account IDs, .env files, AWS credentials
- Store OpenAQ API key in SSM Parameter Store
- Reference in Lambda via environment variable pointing to parameter name
- Include .env.example with placeholder values only

## Code Quality Standards

### Business Logic Separation
- All scoring logic (distance calc, staleness categorization, confidence scoring, window selection) goes in `backend/shared/`
- Pure functions with clear names, single responsibility
- Unit tests for every scoring function
- Tests must pass before deployment

### Error Handling
- API failures: show clear message in UI, don't crash
- Empty station results: show "no nearby stations" message
- Missing data: graceful degradation with fallback sample dataset (clearly labeled)
- Lambda errors: proper logging, return 500 with error message

### Code Hygiene
- No dead code, no commented-out blocks
- No leftover debug logs (console.log, print statements)
- No unused dependencies
- No placeholder/TODO files in final submission
- Small, focused modules with clear names
- Short comments only where logic isn't obvious

### Dependencies
- Pin all versions (no ^ or ~ in package.json)
- Include lockfile (package-lock.json or requirements.txt with hashes)
- Minimal dependencies, avoid bloat

## Git Practices

### Conventional Commits
Use semantic commit messages:
- `feat:` new feature
- `fix:` bug fix
- `docs:` documentation only
- `test:` add or update tests
- `chore:` tooling, config, dependencies

### Commit Strategy
- Small, meaningful commits showing real work during the event
- No massive "initial commit" dumps
- Commit messages describe the why, not just the what

### .gitignore
Must exclude:
- node_modules/, venv/, __pycache__/
- .aws-sam/, build/, dist/, .env
- .DS_Store, Thumbs.db, *.log
- IDE files (.vscode/, .idea/)

## API Integration

### OpenAQ v3 API
- Endpoint: https://api.openaq.org/v3/
- Requires API key (free tier)
- Use `/locations` to find nearby stations by coordinates
- Use `/latest` or `/measurements` for recent PM2.5 readings
- Handle rate limits gracefully

### Open-Meteo Air Quality API
- No key required: https://air-quality-api.open-meteo.com/
- Provides hourly PM2.5 and AQI forecasts
- Request 48 hours of forecast data at ground coordinates

## Frontend Stack
- React 18+ with Vite
- Mobile-first responsive design
- Fast initial load (<3s on 3G)
- Clear visual hierarchy for data freshness and confidence
- Accessible (semantic HTML, ARIA labels where needed)

## Testing Requirements
- Unit tests for all shared/ logic
- Tests run in CI-like fashion before final submission
- Test coverage for: distance calc, staleness categorization, confidence scoring, window selection
- No need for E2E tests given tight timeline

## Documentation Requirements
- README: what it is, architecture diagram, setup, deploy steps, AI tools used
- architecture.md: service diagram, data flow
- writeup.md: problem statement, build process, AWS integration, AI tools
- demo-script.md: shot-by-shot 3-minute video script
- All docs clear and concise, no filler
