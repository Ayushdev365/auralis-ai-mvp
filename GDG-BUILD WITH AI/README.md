# Auralis AI MVP

Auralis AI is a simple coordination engine for non-profit volunteer allocation. This MVP focuses on deterministic volunteer-to-task matching using:

- skills
- location proximity
- urgency
- availability

The app includes:

- a small REST API
- an in-memory data store
- a deterministic matching engine
- predictive shortage forecasting
- high-urgency reallocation planning
- a minimal dashboard
- sample seed data for verification

## Project Structure

```text
auralis_ai/
  api/
    routes.py
  engine/
    scoring.py
  services/
    matching_service.py
  templates/
    dashboard.html
  __init__.py
  ai_adapter.py
  app.py
  models.py
  repository.py
sample_data.py
tests/
  test_matching.py
run.py
requirements.txt
README.md
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run Locally

```bash
python3 run.py
```

Then open:

- Frontend site: `http://127.0.0.1:5000/`
- Minimal dashboard: `http://127.0.0.1:5000/dashboard`
- Volunteers API: `http://127.0.0.1:5000/api/volunteers`
- Tasks API: `http://127.0.0.1:5000/api/tasks`

## Seeded Demo Data

The app starts with:

- 5 volunteers
- 3 tasks

This lets you verify that:

- skill matches dominate the ranking
- closer volunteers rank higher when skills are similar
- high urgency tasks get a stronger overall score

## API Endpoints

### Add volunteer

```bash
curl -X POST http://127.0.0.1:5000/api/volunteers \
  -H "Content-Type: application/json" \
  -d '{
    "skills": ["medical", "triage"],
    "location": {"lat": 28.6139, "lng": 77.2090},
    "availability": true
  }'
```

### List volunteers

```bash
curl http://127.0.0.1:5000/api/volunteers
```

### Add task

```bash
curl -X POST http://127.0.0.1:5000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "required_skills": ["logistics"],
    "location": {"lat": 28.7041, "lng": 77.1025},
    "urgency_level": 4
  }'
```

### List tasks

```bash
curl http://127.0.0.1:5000/api/tasks
```

### Get matches for a task

```bash
curl http://127.0.0.1:5000/api/tasks/1/matches
```

### Forecast shortages

```bash
curl http://127.0.0.1:5000/api/forecast/shortages
```

### Reallocate for a new urgent task

```bash
curl -X POST http://127.0.0.1:5000/api/tasks/reallocate \
  -H "Content-Type: application/json" \
  -d '{
    "required_skills": ["logistics"],
    "location": {"lat": 28.7045, "lng": 77.1100},
    "urgency_level": 5
  }'
```

## Run Verification

```bash
python3 -m unittest discover -s tests
```

## Future AI Integration

The current scoring is deterministic by design. The abstraction point for future AI integration lives in `auralis_ai/ai_adapter.py` and `auralis_ai/services/matching_service.py`, so a Vertex AI or Gemini-based scorer can replace the current rule-based scorer later without changing the API surface.

The new forecasting and reallocation features are also intentionally rule-based for the MVP. They are small planning layers on top of the scorer and can later be replaced or augmented by predictive AI components.
