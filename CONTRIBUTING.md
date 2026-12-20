# Contributing to Clear Air Window

Thank you for your interest in contributing! This project was created for the AWS x WeMakeDevs Winter Hackathon 2026.

## Hackathon Status

This is an active hackathon submission. After the event concludes (December 22, 2026), we'll open it up for community contributions.

## Development Setup

### Prerequisites
- Python 3.12+
- Node.js 20+
- AWS CLI configured
- AWS SAM CLI (for backend deployment)

### Local Development

**Backend:**
```bash
# Install test dependencies
cd backend
pip install -r tests/requirements.txt

# Run unit tests
pytest tests/ -v

# Run specific test file
pytest tests/test_distance.py -v
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

Access at http://localhost:3000

## Code Style

### Python
- Follow PEP 8
- Use type hints where possible
- Keep functions focused and testable
- Write docstrings for public functions

### JavaScript/React
- Use functional components with hooks
- Keep components small and focused
- Use meaningful variable names
- Add comments only where logic isn't obvious

### Git Commits
Use conventional commit messages:
- `feat:` new feature
- `fix:` bug fix
- `docs:` documentation changes
- `test:` add or update tests
- `chore:` tooling, dependencies, config

Example: `feat: add wind speed to forecast recommendations`

## Testing

### Backend
All shared business logic must have unit tests:
```bash
cd backend
pytest tests/ -v --cov=shared
```

### Frontend
Manual testing required (no automated tests for MVP):
- Test on Chrome, Firefox, Safari
- Test mobile viewport (320px - 768px)
- Test API error states and fallback data

## Pull Request Process

(Available after hackathon)

1. Fork the repository
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Make your changes with tests
4. Run tests and verify they pass
5. Commit with conventional commit messages
6. Push and create a pull request
7. Wait for review

## Questions?

Open an issue on GitHub or reach out to the maintainers.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
