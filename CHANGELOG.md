# Changelog

All notable changes to Clear Air Window will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial project scaffolding and directory structure
- AWS SAM template with DynamoDB, Lambda, API Gateway, EventBridge, and Amplify
- Ground configuration for 5 Delhi NCR cricket grounds
- Business logic modules:
  - Distance calculation using Haversine formula
  - Staleness categorization (fresh/ageing/stale)
  - Confidence scoring based on distance and data age
  - Forecast parsing and best window selection
- Comprehensive unit tests for all business logic (pytest)
- Lambda ingest function to fetch OpenAQ data every 30 minutes
- Lambda API function to serve recommendations
- React + Vite frontend with mobile-first design
- UI components: GroundCard, ConfidenceBadge, FreshnessPanel, RecommendationList
- Custom useAirQuality hook for data fetching with 5-minute refresh
- Fallback sample dataset for demo resilience
- Complete documentation:
  - Architecture diagram and service descriptions
  - Project writeup explaining problem, solution, and AWS integration
  - Demo script for 3-minute video
  - Comprehensive README with setup instructions
- Helper scripts for seeding grounds and testing API
- MIT License

### Technical Details
- Backend: Python 3.12, boto3, requests
- Frontend: React 18.3.1, Vite 5.4.11
- Infrastructure: AWS SAM (Serverless Application Model)
- Testing: pytest 7.4.3
- All dependencies pinned (no semver ranges)

### Documentation
- Requirements specification with functional and non-functional requirements
- Design document with architecture, data models, and API contracts
- Task breakdown with 23 implementation tasks across 6 phases
- Steering guidelines for product vision, technical standards, and repo structure

## [1.0.0] - 2026-12-19

### Released
- Initial hackathon submission for AWS x WeMakeDevs Winter Hackathon 2026
