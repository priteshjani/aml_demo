# AML Demo for Financial Service Organization

This repository contains a full-stack AML (Anti-Money Laundering) demo application. It includes a synthetic data generator, a FastAPI backend, and a React frontend with a banking dashboard. It supports both **SQLite** (for local testing) and **Oracle Database** (for production/cloud).

## Features

- **Synthetic Data Generation**: Generates Users, Transactions, and AML Alerts. Supports up to 10 million records.
- **Backend API**: FastAPI-based REST API to serve data and statistics.
- **Dashboard**: React-based frontend using Material UI and Recharts.
- **Dual Database Support**:
  - **SQLite**: Automatic setup for local development.
  - **Oracle Database**: Connects to Autonomous Database via connection string (wallet-less TLS or mTLS).

## Quick Start (Docker)

To build and run locally with SQLite:

1. **Build the image**:
   ```bash
   docker build -t aml-demo .
   ```

2. **Run the container**:
   ```bash
   docker run -p 8080:8080 -e PORT=8080 aml-demo
   ```

3. **Access**: [http://localhost:8080](http://localhost:8080)

## Connecting to Oracle Database

To connect the application to an Oracle Autonomous Database, provide the following environment variables:

- `DB_CONNECT` (or `DB_CONNECTION_STRING`): The Oracle connection string (DSN).
- `DB_USER`: Database username.
- `DB_PASSWORD`: Database password.

### Example Run with Oracle

```bash
docker run -p 8080:8080 \
  -e DB_USER="agent_demo" \
  -e DB_PASSWORD="Agent_D8m0_next" \
  -e DB_CONNECT="(description=(retry_count=20)(retry_delay=3)(address=(protocol=tcps)(port=1521)(host=tpdwg9ne.adb.us-ashburn-1.oraclecloud.com))(connect_data=(service_name=gfce23053262d16_adbdemo_high.adb.oraclecloud.com))(security=(ssl_server_dn_match=no)))" \
  aml-demo
```

## Data Generation

To generate data in the Oracle Database (or SQLite):

**For SQLite (default):**
```bash
cd backend
python3 data_generator.py --count 1000
```

**For Oracle:**
```bash
cd backend
python3 data_generator.py \
  --count 10000 \
  --oracle-user "agent_demo" \
  --oracle-pwd "Agent_D8m0_next" \
  --oracle-dsn "(description=...)"
```
*Note: Ensure `oracledb` is installed (`pip install -r requirements.txt`).*

## Deployment to Cloud Run

This application is configured to deploy to **Cloud Run** with connectivity to a Shared VPC for accessing the Oracle Database.

1. **Build and Push**:
   ```bash
   gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/aml-demo
   ```

2. **Deploy with Shared VPC**:
   ```bash
   gcloud run deploy aml-demo \
     --image gcr.io/YOUR_PROJECT_ID/aml-demo \
     --platform managed \
     --allow-unauthenticated \
     --port 8080 \
     --region us-east4 \
     --vpc-connector=projects/my-service-prj-476616/locations/us-east4/connectors/us-east4-service-connect \
     --vpc-egress=all-traffic \
     --set-env-vars="DB_USER=agent_demo,DB_PASSWORD=Agent_D8m0_next,DB_CONNECT=(description=(retry_count=20)(retry_delay=3)(address=(protocol=tcps)(port=1521)(host=tpdwg9ne.adb.us-ashburn-1.oraclecloud.com))(connect_data=(service_name=gfce23053262d16_adbdemo_high.adb.oraclecloud.com))(security=(ssl_server_dn_match=no)))"
   ```

## Development

- **Backend**: `cd backend && python main.py`
- **Frontend**: `cd frontend && npm run dev`
