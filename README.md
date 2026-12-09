# Application Management Dashboard

Single-page Application Management dashboard built with **React JS**, **Python + FastAPI**, and **SQLite** mock data. All data is scoped by `agent_id` with no login required and no pagination.

## Quick Start (Deployed Single Server)

1. Build the React frontend:
   ```powershell
   cd frontend
   npm install
   npm run build
   ```
2. Start the FastAPI server (serves both the `/api/v1/*` endpoints and the built React app):
   ```powershell
   cd backend
   python -m uvicorn main:app --host 127.0.0.1 --port 8000
   ```
3. Open in your browser:
   - Default agent (`AGT-1001` — Jordan Blake): `http://127.0.0.1:8000/?agent_id=AGT-1001`
   - Agent 2 (`AGT-1002` — Elena Rostova): `http://127.0.0.1:8000/?agent_id=AGT-1002`
   - Agent 3 (`AGT-1003` — Devon Brooks): `http://127.0.0.1:8000/?agent_id=AGT-1003`
   - Interactive Swagger / OpenAPI docs: `http://127.0.0.1:8000/docs`

## API Contracts

See [`API_CONTRACTS.md`](./API_CONTRACTS.md) for full endpoint specifications, query parameters, request/response schemas, and status codes.
