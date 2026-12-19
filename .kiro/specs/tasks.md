# Implementation Tasks: Clear Air Window

## Phase 1: Project Setup & Infrastructure

### Task 1.1: Repository Scaffolding
**Status**: pending
**Priority**: high
**Dependencies**: none

Create the complete directory structure and initial configuration files:
- Root files: .gitignore, LICENSE (MIT), .env.example, README.md (stub)
- Directory structure: backend/, frontend/, config/, docs/
- Backend structure: functions/ingest/, functions/api/, shared/, tests/
- Frontend structure: src/, public/

**Acceptance Criteria**:
- All directories exist per structure.md specification
- .gitignore excludes: node_modules/, venv/, __pycache__/, .aws-sam/, build/, dist/, .env, OS files
- LICENSE contains MIT license text
- .env.example contains placeholder: OPENAQ_API_KEY=your_key_here
- README.md contains project title and brief description

---

### Task 1.2: AWS SAM Template
**Status**: pending
**Priority**: high
**Dependencies**: Task 1.1

Create template.yaml defining all AWS resources:
- 3 DynamoDB tables (grounds, stations, readings) with on-demand billing
- readings_table with TTL enabled (expiresAt attribute)
- 2 Lambda functions (ingest, api) with Python 3.12 runtime
- HTTP API (API Gateway) with CORS enabled
- EventBridge scheduled rule (cron every 30 min) triggering ingest function
- IAM roles with least-privilege permissions
- SSM parameter reference for OpenAQ API key
- Outputs: API endpoint URL, table names

**Acceptance Criteria**:
- `sam validate` passes
- Template includes all resources from design.md
- DynamoDB tables use on-demand billing
- Lambda functions reference shared/ code layer
- EventBridge rule has correct cron expression (rate(30 minutes))
- Outputs include ApiUrl for frontend configuration

---

### Task 1.3: Ground Configuration
**Status**: pending
**Priority**: high
**Dependencies**: Task 1.1

Create config/grounds.json with sample Delhi NCR cricket grounds:
- 3-5 grounds with realistic coordinates
- Each ground: id (UUID), name, latitude, longitude
- Use actual cricket ground locations (e.g., Feroz Shah Kotla, Jawaharlal Nehru Stadium)

**Acceptance Criteria**:
- Valid JSON format
- Each ground has all required fields
- Coordinates are valid (lat: -90 to 90, lon: -180 to 180)
- Ground names are descriptive and realistic

---

## Phase 2: Backend Business Logic

### Task 2.1: Distance Calculation Module
**Status**: pending
**Priority**: high
**Dependencies**: Task 1.1

Implement backend/shared/distance.py:
- `haversine_distance(lat1, lon1, lat2, lon2)` function
- Use Haversine formula for great-circle distance
- Return distance in kilometers (float, 2 decimal places)
- Handle edge cases (same coordinates, antipodal points)

**Acceptance Criteria**:
- Function returns correct distance for known coordinate pairs
- Handles edge cases without errors
- Pure function (no side effects, no external dependencies)

---

### Task 2.2: Staleness Categorization Module
**Status**: pending
**Priority**: high
**Dependencies**: Task 1.1

Implement backend/shared/staleness.py:
- `categorize_staleness(data_age_minutes)` → returns "fresh" | "ageing" | "stale"
- `get_staleness_color(staleness)` → returns hex color code
- Fresh: <60 min (green: #10b981)
- Ageing: 60-180 min (yellow: #f59e0b)
- Stale: >180 min (red: #ef4444)

**Acceptance Criteria**:
- Boundary conditions correct (59 min = fresh, 60 min = ageing, etc.)
- Returns correct color codes
- Pure functions

---

### Task 2.3: Confidence Scoring Module
**Status**: pending
**Priority**: high
**Dependencies**: Task 1.1

Implement backend/shared/confidence.py:
- `calculate_confidence(distance_km, data_age_minutes)` → returns 0-100
- Formula: Base 100, -5 per km (max -50), -0.5 per min (max -50)
- `get_confidence_level(confidence)` → returns "high" | "medium" | "low"
- High: ≥70, Medium: 40-69, Low: <40

**Acceptance Criteria**:
- Confidence score between 0-100 for all inputs
- Edge cases: 0 km + 0 min = 100, 50 km + 360 min = 0
- Confidence level categories correct at boundaries

---

### Task 2.4: Forecast Window Selection Module
**Status**: pending
**Priority**: high
**Dependencies**: Task 1.1

Implement backend/shared/forecast.py:
- `parse_forecast(forecast_data, ground_coords)` → list of hourly readings
- `find_best_window(forecast_hours, exclude_dark=True)` → best 2-hour window
- Exclude 10 PM - 6 AM if exclude_dark=True
- Find consecutive 2 hours with lowest average PM2.5
- `generate_recommendation(ground_name, window, confidence)` → plain sentence

**Acceptance Criteria**:
- Correctly parses Open-Meteo API response format
- Finds optimal 2-hour window in 48-hour forecast
- Excludes dark hours correctly
- Recommendation sentence is clear and plain-language

---

### Task 2.5: Unit Tests for Business Logic
**Status**: pending
**Priority**: high
**Dependencies**: Tasks 2.1, 2.2, 2.3, 2.4

Create comprehensive unit tests:
- backend/tests/test_distance.py (5+ test cases)
- backend/tests/test_staleness.py (boundary tests)
- backend/tests/test_confidence.py (edge cases)
- backend/tests/test_forecast.py (window selection, dark hour exclusion)
- Use pytest framework
- Create requirements.txt with pytest pinned

**Acceptance Criteria**:
- All tests pass with `pytest backend/tests/`
- Test coverage includes edge cases and boundaries
- Tests are fast (<1s total execution time)
- No external API calls in tests (use mock data)

---

## Phase 3: Lambda Functions

### Task 3.1: Lambda Ingest Function
**Status**: pending
**Priority**: high
**Dependencies**: Tasks 2.1, 2.2, 2.3

Implement backend/functions/ingest/index.py:
- Read grounds from grounds_table
- For each ground, query OpenAQ v3 API for nearby stations
- Find nearest station and get latest PM2.5 reading
- Calculate distance, staleness, confidence
- Write reading to readings_table with TTL
- Update stations_table if new stations found
- Log summary (success/failure counts)
- Create requirements.txt: boto3, requests

**Acceptance Criteria**:
- Function completes within 60s timeout
- Handles OpenAQ API failures gracefully (retry 3x)
- Writes correct data format to DynamoDB
- Sets TTL to 24 hours from current time
- Logs structured output for CloudWatch

---

### Task 3.2: Lambda API Function
**Status**: pending
**Priority**: high
**Dependencies**: Tasks 2.1, 2.2, 2.3, 2.4, 3.1

Implement backend/functions/api/index.py:
- Handle GET /recommendations request
- Read grounds from grounds_table
- Get latest reading for each ground from readings_table
- Query Open-Meteo API for 48h forecast per ground
- Find best 2-hour window using forecast.py
- Calculate adjusted score (forecast × confidence)
- Rank grounds by adjusted score
- Generate recommendations
- Return JSON response per design.md schema
- Create requirements.txt: boto3, requests

**Acceptance Criteria**:
- Returns valid JSON matching response schema
- Completes within 10s timeout
- Handles missing readings gracefully (returns partial data)
- Handles Open-Meteo failures (logs warning, continues)
- Returns 200 for success, 500 for DynamoDB failures
- CORS headers included in response

---

## Phase 4: Frontend Development

### Task 4.1: Frontend Project Setup
**Status**: pending
**Priority**: high
**Dependencies**: Task 1.1

Initialize React + Vite project:
- Create package.json with pinned versions (no ^ or ~)
- Dependencies: react@18.3.1, react-dom@18.3.1
- DevDependencies: vite@5.4.11, @vitejs/plugin-react
- Create vite.config.js with API proxy for development
- Create index.html with meta tags (viewport, description)
- Create src/main.jsx and src/App.jsx (stub)
- Create src/styles/index.css
- Run `npm install` to generate package-lock.json

**Acceptance Criteria**:
- `npm run dev` starts dev server successfully
- All dependency versions pinned
- package-lock.json committed
- Vite configured for React

---

### Task 4.2: API Client & Custom Hook
**Status**: pending
**Priority**: high
**Dependencies**: Task 4.1

Implement data fetching layer:
- src/lib/api.js: fetchRecommendations() function
- Uses environment variable VITE_API_URL for API Gateway endpoint
- Handles fetch errors, returns fallback data if API fails
- src/hooks/useAirQuality.js: custom hook
- Fetches on mount and every 5 minutes
- Returns { grounds, loading, error, lastUpdated, refetch }
- Loads public/fallback-data.json if API fails

**Acceptance Criteria**:
- API client handles network errors gracefully
- Custom hook updates data periodically
- Fallback data loads if API unavailable
- Loading and error states exposed to components

---

### Task 4.3: UI Components
**Status**: pending
**Priority**: high
**Dependencies**: Task 4.2

Implement React components:
- src/components/FreshnessPanel.jsx: Legend for fresh/ageing/stale
- src/components/ConfidenceBadge.jsx: Visual badge (high/medium/low)
- src/components/GroundCard.jsx: Card displaying ground data
  - Ground name, coordinates
  - Current PM2.5, station info, staleness badge
  - Confidence badge and percentage
  - Recommended window and plain sentence
- src/components/RecommendationList.jsx: Grid of GroundCard components
- src/App.jsx: Main app with header, freshness panel, recommendation list, footer

**Acceptance Criteria**:
- All components render without errors
- Mobile-first responsive (320px - 1920px)
- Semantic HTML (proper heading hierarchy, ARIA labels)
- Clear visual hierarchy

---

### Task 4.4: Styling & Mobile Optimization
**Status**: pending
**Priority**: medium
**Dependencies**: Task 4.3

Implement CSS:
- src/styles/index.css: global styles and component styles
- CSS custom properties for colors (from design.md)
- Mobile-first media queries
- Flexbox/Grid layouts
- Confidence and staleness color coding
- Fast initial load optimizations (minimal CSS)

**Acceptance Criteria**:
- App looks good on mobile (320px width)
- Responsive breakpoints at 640px, 1024px
- Color scheme matches design.md
- Initial CSS bundle <10KB

---

### Task 4.5: Fallback Sample Data
**Status**: pending
**Priority**: medium
**Dependencies**: Task 4.2

Create public/fallback-data.json:
- Sample response matching API schema
- 3 grounds with realistic data
- Mix of fresh/ageing/stale readings
- Different confidence levels (high/medium/low)
- Clearly labeled as sample data

**Acceptance Criteria**:
- Valid JSON matching response schema from design.md
- Demonstrates all UI states (fresh/ageing/stale, high/medium/low confidence)
- File size <5KB

---

## Phase 5: Documentation

### Task 5.1: Architecture Documentation
**Status**: pending
**Priority**: medium
**Dependencies**: Task 1.2

Create docs/architecture.md:
- ASCII diagram of AWS services and data flow
- Description of each component
- Data model (DynamoDB table schemas)
- API endpoints and request/response formats
- Deployment architecture

**Acceptance Criteria**:
- Diagram is clear and accurate
- All AWS services documented
- Data flow explained step-by-step

---

### Task 5.2: Writeup Document
**Status**: pending
**Priority**: medium
**Dependencies**: Phase 2, Phase 3, Phase 4

Create docs/writeup.md:
- Problem statement (winter smog, cricket practice scheduling)
- Solution approach (data transparency, confidence scoring)
- Build process (tech stack, design decisions)
- AWS integration (why each service, how they fit together)
- AI tools used (Kiro, any other tools)
- Challenges and solutions
- Future improvements

**Acceptance Criteria**:
- Clear problem/solution narrative
- Technical details justify choices
- Honest about AI tool usage
- 1000-1500 words, concise and focused

---

### Task 5.3: Demo Script
**Status**: pending
**Priority**: medium
**Dependencies**: Phase 2, Phase 3, Phase 4

Create docs/demo-script.md:
- Shot-by-shot breakdown for 3-minute video
- Introduction (0:00-0:30): Problem statement
- Live app demo (0:30-1:30): Show UI, data freshness, confidence scores
- AWS console tour (1:30-2:30): Show EventBridge, Lambda, DynamoDB, API Gateway, Amplify
- Conclusion (2:30-3:00): Impact, AWS benefits, next steps
- Include specific talking points and screen captures to show

**Acceptance Criteria**:
- Timeline adds up to 3 minutes
- Clear shot descriptions
- Highlights key differentiators (confidence scoring, staleness)
- Shows all AWS services in use

---

### Task 5.4: README Documentation
**Status**: pending
**Priority**: high
**Dependencies**: Phase 2, Phase 3, Phase 4

Create comprehensive README.md:
- Project description and purpose
- Architecture diagram (reference docs/architecture.md)
- Features list
- Tech stack
- Prerequisites (AWS CLI, SAM CLI, Node.js, Python 3.12)
- Setup instructions:
  1. Clone repo
  2. Configure OpenAQ API key in SSM
  3. Deploy backend: `sam build && sam deploy --guided`
  4. Seed grounds table
  5. Configure frontend VITE_API_URL
  6. Deploy frontend to Amplify
- Local development instructions
- Testing instructions
- AWS services used (list with brief descriptions)
- AI tools used (Kiro)
- Credits and licenses
- Screenshots (optional, if time permits)

**Acceptance Criteria**:
- Clear, step-by-step setup instructions
- Anyone can deploy following the README
- All AWS services listed
- No marketing fluff, technical and precise
- <2000 words

---

## Phase 6: Final Polish

### Task 6.1: Integration Testing
**Status**: pending
**Priority**: high
**Dependencies**: Phase 2, Phase 3, Phase 4

Manual end-to-end testing:
- Deploy all AWS resources via SAM
- Verify EventBridge triggers ingest Lambda
- Check DynamoDB for ingested data
- Call API Gateway endpoint and verify response
- Load frontend and verify UI displays correctly
- Test on mobile device (or Chrome DevTools mobile view)
- Test error states (disable Lambda, verify fallback works)

**Acceptance Criteria**:
- Full workflow works end-to-end
- All AWS services operational
- UI displays real data correctly
- Error handling works (fallback data loads)
- Mobile responsive design confirmed

---

### Task 6.2: Code Quality Pass
**Status**: pending
**Priority**: high
**Dependencies**: All implementation tasks

Final cleanup:
- Run pytest and verify all tests pass
- Remove any console.log() or print() debug statements
- Remove commented-out code blocks
- Remove unused imports and dependencies
- Verify no secrets in code (API keys, account IDs)
- Run linter if time permits (flake8 for Python, ESLint for JS)
- Verify conventional commit messages throughout history

**Acceptance Criteria**:
- All unit tests pass
- No debug logs in code
- No dead code
- No secrets committed
- Clean git history with semantic commits

---

### Task 6.3: Repository Structure Verification
**Status**: pending
**Priority**: high
**Dependencies**: All tasks

Final structure check:
- Verify directory structure matches structure.md exactly
- Verify all required files present
- Verify .gitignore excludes correct files
- Verify no build artifacts committed (.aws-sam/, dist/, node_modules/)
- Verify LICENSE file present (MIT)
- Verify .env.example present (not .env)
- Verify lockfiles present (package-lock.json, Python requirements with hashes)

**Acceptance Criteria**:
- Repository structure matches specification
- No forbidden files present
- All required files present
- Clean, professional repository ready for submission

---

## Summary

**Total Tasks**: 23
**High Priority**: 17
**Medium Priority**: 6

**Estimated Timeline**:
- Phase 1: 2 hours
- Phase 2: 3 hours
- Phase 3: 3 hours
- Phase 4: 4 hours
- Phase 5: 2 hours
- Phase 6: 2 hours
**Total**: ~16 hours (comfortable for Sunday deadline)

**Critical Path**: 
Task 1.1 → Task 1.2 → Tasks 2.1-2.4 → Task 2.5 → Task 3.1 → Task 3.2 → Task 4.1 → Task 4.2 → Task 4.3 → Task 6.1

**Parallelizable Work**:
- Documentation (Phase 5) can be written while testing (Phase 6)
- Frontend (Phase 4) can start once API contract is defined (after Task 3.2 design)
