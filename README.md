# Clear Air Window

A mobile-first web app that helps cricket captains choose the best practice ground and time window based on real-time air quality data with transparent confidence scoring.

Built for the AWS x WeMakeDevs Winter Hackathon 2026.

## The Problem

During winter smog season, cricket captains need to pick safe practice times and grounds. Most air quality apps show a single number without context - hiding how far away the monitoring station is or how old the data might be. This can lead to decisions based on unreliable information.

## Our Solution

Clear Air Window provides **data transparency over false precision**:
- Shows how far away each monitoring station is
- Displays when stations last reported (fresh/ageing/stale)
- Calculates confidence scores based on distance and data age
- Recommends the best 2-hour practice window in the next 48 hours
- Ranks grounds by air quality adjusted for confidence

## Features

- 🌍 Real-time PM2.5 data from OpenAQ monitoring stations
- 📊 48-hour air quality forecasts from Open-Meteo
- 🎯 Confidence scoring (distance + data age)
- ⏰ Smart 2-hour practice window recommendations
- 📱 Mobile-first responsive design
- 🔄 Automatic data refresh every 30 minutes
- 💪 Offline demo mode with fallback data

## Tech Stack

**Backend**: Python 3.12, AWS Lambda, DynamoDB  
**Frontend**: React 18, Vite  
**APIs**: OpenAQ v3, Open-Meteo Air Quality  
**Infrastructure**: AWS SAM (IaC)

## AWS Services

- **EventBridge**: Scheduled data ingestion every 30 minutes
- **Lambda**: Serverless functions for data ingest and API
- **DynamoDB**: NoSQL database with TTL for automatic cleanup
- **API Gateway**: HTTP API for frontend-backend communication
- **Amplify Hosting**: Static site hosting with CDN
- **Systems Manager Parameter Store**: Secure API key storage

## Prerequisites

- AWS Account with CLI configured
- AWS SAM CLI installed
- Python 3.12
- Node.js 20+
- OpenAQ API key (free at https://openaq.org/)

## Setup & Deployment

### 1. Clone and Configure

```powershell
git clone <your-repo-url>
cd clear-air-window
```

### 2. Store OpenAQ API Key

```powershell
aws ssm put-parameter --name "/clearairwindow/openaq-api-key" --value "your_key_here" --type "SecureString"
```

### 3. Deploy Backend

```powershell
sam build
sam deploy --guided
```

Save the API Gateway endpoint URL from the outputs.

### 4. Seed Grounds Data

Create a JSON file for DynamoDB batch write:

```powershell
# Create seed data from config/grounds.json
# Format: { "TableName": [ { "PutRequest": { "Item": {...} } }, ... ] }
# Then run:
aws dynamodb batch-write-item --request-items file://seed-grounds.json
```

Or use the AWS Console:
1. Go to DynamoDB > Tables > clearairwindow-grounds-dev
2. Click "Create item"
3. Add items from `config/grounds.json` manually

### 5. Deploy Frontend

**Option A: AWS Amplify (Recommended)**

1. Go to AWS Amplify Console
2. Click "New app" > "Host web app"
3. Connect your GitHub repository
4. Configure build settings:
   - Build command: `npm run build`
   - Base directory: `frontend`
   - Output directory: `dist`
5. Add environment variable:
   - Key: `VITE_API_URL`
   - Value: (API Gateway URL from SAM deploy output)
6. Deploy automatically on push to main

**Option B: Local Development**

```powershell
cd frontend
cp .env.example .env
# Edit .env and add your API Gateway URL: VITE_API_URL=https://...
npm install
npm run dev
```

Access at http://localhost:3000

## Local Development

**Run backend unit tests**:
```powershell
cd backend
python -m pip install -r tests/requirements.txt
python -m pytest tests/ -v
```

**Start frontend dev server**:
```powershell
cd frontend
npm install
npm run dev
# Access at http://localhost:3000
```

**Validate SAM template**:
```powershell
sam validate
```

**Build Lambda packages locally**:
```powershell
sam build
```

## Architecture

See [docs/architecture.md](docs/architecture.md) for detailed architecture diagrams and data flow.

## AI Tools Used

- **Kiro IDE**: AI-powered development environment for code generation, testing, and documentation

## Demo

See [docs/demo-script.md](docs/demo-script.md) for the 3-minute video walkthrough.

## Contributing

This is a hackathon submission project. Contributions are welcome after the event concludes.

## License

MIT License - see [LICENSE](LICENSE) for details.

## Credits

- Air quality data: [OpenAQ](https://openaq.org/)
- Weather forecasts: [Open-Meteo](https://open-meteo.com/)
- Built with ❤️ for the AWS x WeMakeDevs Winter Hackathon 2026
