# =============================================================================
# Backend Dockerfile
# =============================================================================
# A Dockerfile is a recipe for building a container image. Each line creates
# a "layer" that gets cached — so if requirements.txt hasn't changed, Docker
# skips reinstalling packages (much faster rebuilds).
# =============================================================================

# Start from the official Python 3.13 image. "slim" is a minimal version
# without extras like a C compiler — keeps the image small (~150MB vs ~900MB).
FROM python:3.13-slim

# Set the working directory inside the container. All subsequent commands
# (COPY, RUN, CMD) run relative to /app.
WORKDIR /app

# Upgrade pip to the latest version to avoid warnings and compatibility issues.
RUN pip install --upgrade pip

# Copy ONLY requirements.txt first, then install. This is a Docker caching
# trick: since dependencies change less often than code, this layer stays
# cached even when you edit your Python files.
COPY requirements.txt .
RUN pip install -r requirements.txt

# The command that runs when the container starts:
#   1. alembic upgrade head — runs any pending database migrations
#   2. uvicorn main:app     — starts the FastAPI server
#      --host 0.0.0.0       — listen on all interfaces (required in Docker)
#      --port 8000           — the port the server runs on
#      --reload              — auto-restart when code changes (dev only)
CMD ["sh", "-c", "alembic upgrade head && uvicorn main:app --host 0.0.0.0 --port 8000 --reload"]
