---
inclusion: always
---

# Repository Structure

This structure is mandatory for the final submission. Keep it clean and tidy.

```
/
├── README.md                   # Main project documentation
├── LICENSE                     # MIT license
├── .gitignore                  # Comprehensive ignore rules
├── .env.example                # Placeholder values only
├── template.yaml               # AWS SAM template
├── backend/
│   ├── functions/
│   │   ├── ingest/            # EventBridge -> fetch OpenAQ -> DynamoDB
│   │   │   ├── index.py (or .js)
│   │   │   └── requirements.txt (or package.json)
│   │   └── api/               # API Gateway -> query DynamoDB -> return recommendations
│   │       ├── index.py (or .js)
│   │       └── requirements.txt (or package.json)
│   ├── shared/                # Pure business logic (importable by both functions)
│   │   ├── distance.py        # Haversine distance calculation
│   │   ├── staleness.py       # Categorize data age (fresh/ageing/stale)
│   │   ├── confidence.py      # Compute confidence score from distance + age
│   │   ├── forecast.py        # Parse Open-Meteo forecast, pick best window
│   │   └── __init__.py
│   └── tests/                 # Unit tests for shared/ logic
│       ├── test_distance.py
│       ├── test_staleness.py
│       ├── test_confidence.py
│       └── test_forecast.py
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.js
│   ├── public/
│   │   └── fallback-data.json  # Sample dataset for demo resilience
│   └── src/
│       ├── main.jsx
│       ├── App.jsx
│       ├── components/
│       │   ├── GroundCard.jsx
│       │   ├── FreshnessPanel.jsx
│       │   ├── ConfidenceBadge.jsx
│       │   └── RecommendationList.jsx
│       ├── hooks/
│       │   └── useAirQuality.js  # Fetch data from API Gateway
│       ├── lib/
│       │   └── api.js            # API client
│       └── styles/
│           └── index.css
├── config/
│   └── grounds.json           # Ground definitions (name, lat, lon)
├── docs/
│   ├── architecture.md        # Architecture diagram + data flow
│   ├── writeup.md            # Problem, build process, AWS usage, AI tools
│   └── demo-script.md        # 3-minute video shot list
└── .kiro/
    ├── specs/                # Requirements, design, implementation tasks
    └── steering/             # This file and product/tech guidelines
```

## Directory Rules

### Root Level
- Keep root clean: only essential config files
- No build artifacts, no test outputs
- .gitignore must catch all generated files

### backend/
- `functions/`: one folder per Lambda function
- `shared/`: pure, testable business logic (no AWS SDK calls here)
- `tests/`: mirrors the structure of `shared/`

### frontend/
- Standard Vite + React structure
- `components/`: presentational React components
- `hooks/`: data fetching and state management
- `lib/`: utilities and API client
- `public/`: static assets and fallback data

### config/
- JSON files for static configuration
- No secrets here, only public coordinate data

### docs/
- Markdown only
- Clear, structured, no fluff
- Judges will read this, make it count

## File Naming Conventions
- Lowercase with hyphens for files: `demo-script.md`, `grounds.json`
- PascalCase for React components: `GroundCard.jsx`
- snake_case for Python: `test_distance.py`
- camelCase for JavaScript: `useAirQuality.js`

## What Not to Include
- No `node_modules/`, `venv/`, `__pycache__/`
- No `.aws-sam/`, `build/`, `dist/`
- No `.env` files (use .env.example only)
- No OS files (`.DS_Store`, `Thumbs.db`)
- No IDE config (`.vscode/`, `.idea/`) unless essential for the project
- No unused dependencies or dead code
- No placeholder "TODO" files in final submission
