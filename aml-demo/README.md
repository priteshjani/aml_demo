# AML Demo for Financial Service Organization

This repository contains a full-stack AML (Anti-Money Laundering) demo application. It includes a synthetic data generator, a FastAPI backend, and a React frontend with a banking dashboard.

## Features

- **Synthetic Data Generation**: Generates Users, Transactions, and AML Alerts. Supports up to 10 million records.
- **Backend API**: FastAPI-based REST API to serve data and statistics.
- **Dashboard**: React-based frontend using Material UI and Recharts to visualize transaction volumes and alerts.
- **Dockerized**: Ready for deployment on Cloud Run or any Docker-compatible environment.

## Directory Structure

- `backend/`: Python FastAPI application and data generator.
- `frontend/`: React application (Vite).
- `Dockerfile`: Multi-stage Dockerfile for the combined application.

## Quick Start (Docker)

To build and run the application using Docker:

1. **Build the image**:
   ```bash
   docker build -t aml-demo .
   ```

2. **Run the container**:
   ```bash
   docker run -p 8080:8080 -e PORT=8080 aml-demo
   ```

3. **Access the application**:
   Open [http://localhost:8080](http://localhost:8080) in your browser.

## Data Generation

The application automatically generates 1000 records on startup if the database (`aml.db`) does not exist.

To generate a custom number of records (e.g., 10 million):

1. **Run the script directly**:
   ```bash
   cd backend
   python3 data_generator.py --count 10000000
   ```
   *Note: Generating 10 million records will take time and disk space.*

## Deployment to Cloud Run

1. **Build and Push the image**:
   ```bash
   gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/aml-demo
   ```

2. **Deploy to Cloud Run**:
   ```bash
   gcloud run deploy aml-demo \
     --image gcr.io/YOUR_PROJECT_ID/aml-demo \
     --platform managed \
     --allow-unauthenticated \
     --port 8080
   ```

## Development

### Backend

```bash
cd backend
pip install -r requirements.txt
python main.py
```
API docs available at `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```
Frontend available at `http://localhost:5173`.
