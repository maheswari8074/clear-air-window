---
inclusion: always
---

# Product Vision: Clear Air Window

## Purpose
Help campus cricket captains pick the best time and ground for winter practice by comparing real-time air quality across multiple grounds and predicting the clearest air window in the next 48 hours.

## Target User
Cricket captain with a smartphone, needs a quick decision during winter smog season. No login, no onboarding, just open and see recommendations.

## Core Value Proposition
**Data transparency over false precision.** Most air quality apps show a single number without context. We show:
- How far away the monitoring station is
- When it last reported
- A confidence score that reflects both distance and data age
- Clear "fresh/ageing/stale" labels so captains know if they can trust the reading

## Key Behaviors

### Ground Configuration
- Grounds are defined in `config/grounds.json` with name, lat, lon
- Example: "Main Ground", "Practice Net A", "City Stadium"

### Real-time Air Quality
- For each ground, query OpenAQ v3 API for nearby PM2.5 monitoring stations
- Display: nearest station name, distance (km), latest PM2.5 value, timestamp, staleness label
- Staleness categories:
  - **Fresh** (<1h old): green badge, full confidence
  - **Ageing** (1-3h old): yellow badge, reduced confidence
  - **Stale** (>3h old): red badge, low confidence

### Confidence Scoring
- Distance penalty: closer stations = higher confidence
- Age penalty: fresher data = higher confidence
- Never hide uncertainty. If the nearest station is 15 km away with 6-hour-old data, the UI must say "low confidence" plainly.

### Forecast & Recommendation
- Use Open-Meteo Air Quality API (no key needed) for hourly PM2.5/AQI forecast at each ground's coordinates
- Recommend best 2-hour practice window in next 48 hours per ground
- Exclude dark hours (before 6 AM, after 7 PM)
- Rank grounds by predicted air quality adjusted by confidence score
- Each recommendation includes one plain-sentence explanation

### Mobile-First UI
- Clean, fast React + Vite frontend
- Works well on phones (captains check on the go)
- No unnecessary clicks or complexity
- Visible data freshness panel and confidence badges

## Non-Goals
- Historical trends or analytics
- User accounts or personalization
- Push notifications
- Multi-sport support (cricket only for MVP)

## Demo Requirements
- Must show stale vs. fresh data comparison clearly
- Must show confidence scoring in action
- Must be deployable and runnable for judges
- Fallback sample dataset if upstream APIs fail
