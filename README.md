# SHIFT Code Tracker

A FastAPI application for tracking Borderlands 4 SHIFT codes with JSON storage, Docker support, and Kubernetes deployment.

## Features

- Store SHIFT codes with expiration dates, rewards, and activation times
- Support for permanent codes (no expiration)
- REST API for retrieving and updating codes
- Mock external data source integration
- JSON file persistence
- Docker containerization
- Kubernetes deployment with persistent storage

## Development

### Setup
```bash
pip install -r requirements.txt
```

### Run Tests
```bash
pytest --cov=app tests/
```

### Run Application
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Docker
```bash
docker build -t shift-code-tracker .
docker run -p 8000:8000 -v ./data:/app/data shift-code-tracker
```

### Kubernetes
```bash
kubectl apply -f k8s/
```

## API Endpoints

- `GET /codes` - Retrieve all SHIFT codes
- `POST /codes/refresh` - Fetch new codes from external sources
- `GET /health` - Health check endpoint
