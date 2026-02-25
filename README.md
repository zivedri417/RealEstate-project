# Real Estate Project

## Prerequisites
- Node.js (v18+)
- Python (v3.8+)

## How to Run

### 1. Backend API
The backend runs on Python/FastAPI.
Open a terminal:
```bash
cd backend
# Activate virtual environment if not active
source venv/bin/activate
# Start the server
uvicorn main:app --reload
```
The API will run at http://127.0.0.1:8000

### 2. Frontend Application
The frontend runs on React/Vite.
Open a **new** terminal:
```bash
cd frontend
# Install dependencies (first time only)
npm install
# Start the dev server
npm run dev
```
The application will be available at http://localhost:5173
