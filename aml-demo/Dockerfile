# Stage 1: Build React Frontend
FROM node:22-alpine AS frontend-builder
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# Stage 2: Python Backend
FROM python:3.12-slim
WORKDIR /app

# Install dependencies
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code
COPY backend/ ./backend

# Copy built frontend assets
COPY --from=frontend-builder /app/frontend/dist ./frontend/dist

# Environment variables
ENV PORT=8080

# Run the application
# We need to run from the root so that paths like "aml.db" (defaults to cwd) work,
# or adjust paths in code. The code assumes "aml.db" in current dir.
# Also main.py expects static files at "../frontend/dist".
# So if we run from /app/backend, "../frontend/dist" resolves to /app/frontend/dist, which is correct.
WORKDIR /app/backend
CMD uvicorn main:app --host 0.0.0.0 --port ${PORT}
