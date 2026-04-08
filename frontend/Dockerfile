# =============================================================================
# Frontend Dockerfile
# =============================================================================
# Builds the container for the React development server.
# In dev, Vite serves files directly with hot module replacement (HMR).
# =============================================================================

# Node 22 LTS on Alpine Linux. Alpine is a tiny Linux distro (~5MB) that
# keeps Docker images small.
FROM node:22-alpine

WORKDIR /app

# Copy package files and install dependencies. The * on package-lock.json
# makes it optional — if it doesn't exist yet, the COPY won't fail.
# Like the backend, we copy dependency files first for Docker layer caching.
COPY package.json package-lock.json* ./
RUN npm install

# Start the Vite dev server. The --host and --port flags are set in
# package.json's "dev" script.
CMD ["npm", "run", "dev"]
