# Docker Deployment Guide

Complete guide to deploying TraceLens using Docker.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Quick Start](#quick-start)
3. [Docker Compose](#docker-compose)
4. [Manual Docker Build](#manual-docker-build)
5. [Configuration](#configuration)
6. [Production Deployment](#production-deployment)
7. [Troubleshooting](#troubleshooting)

## Prerequisites

- Docker 20.10 or higher
- Docker Compose 2.0 or higher (optional, for docker-compose)
- API keys for LLM providers (Gemini or HuggingFace)

## Quick Start

### Step 1: Clone Repository

```bash
git clone <repository-url>
cd TraceLens
```

### Step 2: Set Up Environment Variables

Create a `.env` file in the project root:

```bash
# LLM Configuration
GEMINI_API_KEY=your-gemini-api-key
HUGGINGFACE_API_KEY=your-huggingface-token
LLM_PROVIDER=gemini

# Server Configuration (optional)
PORT=8000
DEBUG=False
```

### Step 3: Build and Run with Docker Compose

```bash
# Build and start
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

### Step 4: Verify Deployment

```bash
# Health check
curl http://localhost:8000/health

# View API docs
# Open browser: http://localhost:8000/docs
```

## Docker Compose

### Basic Usage

```bash
# Start services
docker-compose up

# Start in background (detached)
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f tracelens

# Restart services
docker-compose restart
```

### Environment Variables

Docker Compose automatically loads variables from `.env` file. You can also override them:

```bash
# Override port
PORT=8080 docker-compose up

# Override LLM provider
LLM_PROVIDER=huggingface docker-compose up
```

### Volume Mounts

The `docker-compose.yml` mounts a `./temp` directory for temporary file storage:

```bash
# Create temp directory
mkdir -p temp

# Ensure proper permissions
chmod 777 temp
```

## Manual Docker Build

### Build Image

```bash
# Build Docker image
docker build -t tracelens:latest .

# Build with tag
docker build -t tracelens:v1.0.0 .
```

### Run Container

```bash
# Run with environment variables
docker run -d \
  --name tracelens \
  -p 8000:8000 \
  -e GEMINI_API_KEY=your-key \
  -e LLM_PROVIDER=gemini \
  -v $(pwd)/temp:/app/temp \
  tracelens:latest

# Run with .env file
docker run -d \
  --name tracelens \
  -p 8000:8000 \
  --env-file .env \
  -v $(pwd)/temp:/app/temp \
  tracelens:latest
```

### Container Management

```bash
# View logs
docker logs tracelens

# Follow logs
docker logs -f tracelens

# Stop container
docker stop tracelens

# Start container
docker start tracelens

# Remove container
docker rm tracelens

# Execute commands in container
docker exec -it tracelens bash
```

## Configuration

### Environment Variables

All configuration is done through environment variables:

```bash
# LLM Configuration
LLM_PROVIDER=gemini              # or huggingface
LLM_MODEL=gemini-2.5-flash      # Model name
GEMINI_API_KEY=your-key         # Required for Gemini
HUGGINGFACE_API_KEY=your-token  # Optional for HuggingFace

# Server Configuration
HOST=0.0.0.0                    # Bind address
PORT=8000                       # Port number
DEBUG=False                     # Debug mode

# File Processing
MAX_FILE_SIZE_MB=100           # Max ZIP file size
TEMP_DIR=/app/temp             # Temp directory
```

### Using .env File

Create `.env` file in project root:

```bash
GEMINI_API_KEY=your-key
HUGGINGFACE_API_KEY=your-token
LLM_PROVIDER=gemini
PORT=8000
DEBUG=False
```

Docker Compose automatically loads this file.

## Production Deployment

### Security Best Practices

1. **Never commit .env file**
   ```bash
   # .env is already in .gitignore
   ```

2. **Use secrets management**
   ```bash
   # Docker secrets (Docker Swarm)
   echo "your-api-key" | docker secret create gemini_api_key -
   
   # Kubernetes secrets
   kubectl create secret generic tracelens-secrets \
     --from-literal=GEMINI_API_KEY=your-key
   ```

3. **Limit container resources**
   ```yaml
   # docker-compose.yml
   deploy:
     resources:
       limits:
         cpus: '2'
         memory: 2G
       reservations:
         cpus: '1'
         memory: 1G
   ```

4. **Use read-only filesystem where possible**
   ```yaml
   read_only: true
   tmpfs:
     - /app/temp
   ```

### Production docker-compose.yml

```yaml
version: '3.8'

services:
  tracelens:
    build: .
    container_name: tracelens-api
    ports:
      - "8000:8000"
    environment:
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - LLM_PROVIDER=gemini
      - DEBUG=False
    volumes:
      - ./temp:/app/temp
    restart: always
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
```

### Reverse Proxy Setup (Nginx)

```nginx
server {
    listen 80;
    server_name tracelens.example.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeout for LLM processing
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }
}
```

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose logs tracelens

# Check if port is available
lsof -i :8000

# Check container status
docker ps -a
```

### LLM Not Working

```bash
# Verify environment variables
docker exec tracelens env | grep API_KEY

# Test LLM service
docker exec tracelens python -c "from src.llm import LLMService; s=LLMService(); print(s.is_available())"
```

### Permission Errors

```bash
# Fix temp directory permissions
chmod 777 temp

# Or run with proper user
docker run -u $(id -u):$(id -g) ...
```

### Build Failures

```bash
# Clean build (no cache)
docker build --no-cache -t tracelens:latest .

# Check Dockerfile syntax
docker build --target builder -t tracelens:builder .
```

### Out of Memory

```bash
# Increase Docker memory limit
# Docker Desktop: Settings > Resources > Memory

# Or limit container memory
docker run --memory="2g" ...
```

## Advanced Usage

### Multi-stage Build Benefits

The Dockerfile uses multi-stage build to:
- Reduce final image size
- Separate build and runtime dependencies
- Improve security (fewer packages in runtime)

### Custom Port

```bash
# Change port mapping
docker run -p 8080:8000 tracelens:latest

# Or in docker-compose.yml
ports:
  - "8080:8000"
```

### Health Checks

The container includes health checks:

```bash
# Check health status
docker inspect --format='{{.State.Health.Status}}' tracelens

# View health check logs
docker inspect tracelens | grep -A 10 Health
```

### Development Mode

For development with hot reload:

```yaml
# docker-compose.dev.yml
version: '3.8'
services:
  tracelens:
    build: .
    volumes:
      - ./src:/app/src  # Mount source code
      - ./main.py:/app/main.py
    environment:
      - DEBUG=True
    command: uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
```

Run with:
```bash
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
```

## Image Size Optimization

The multi-stage build results in:
- **Builder stage**: ~500MB (includes build tools)
- **Runtime stage**: ~200MB (only runtime dependencies)
- **Final image**: ~200MB (optimized)

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Build and Push Docker Image

on:
  push:
    tags:
      - 'v*'

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Build Docker image
        run: docker build -t tracelens:${{ github.ref_name }} .
      - name: Push to registry
        run: |
          echo ${{ secrets.DOCKER_PASSWORD }} | docker login -u ${{ secrets.DOCKER_USERNAME }} --password-stdin
          docker push tracelens:${{ github.ref_name }}
```

## Monitoring

### View Container Stats

```bash
# Real-time stats
docker stats tracelens

# Container logs
docker logs -f tracelens
```

### Log Aggregation

For production, consider:
- Docker logging drivers
- ELK stack
- Prometheus + Grafana
- Cloud logging services

---

For more information, see:
- [Quick Start Guide](QUICK_START.md)
- [Configuration Guide](CONFIGURATION.md)
- [API Documentation](API_DOCUMENTATION.md)
