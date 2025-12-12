# SummonMind Backend Screening Assignment

This is a minimal FastAPI-based backend service that:
- Validates input data using a schema
- Resolves computed fields using {{fieldName}} syntax
- Evaluates declarative rules safely
- Applies recursion depth guard (max depth = 5)

---

## 1. Setup Instructions

### Activate virtual environment (Windows PowerShell)
.\venv\Scripts\Activate.ps1

### Install dependencies
pip install -r requirements.txt

### Run the server
uvicorn main:app --reload --port 8000

Server URL:
http://127.0.0.1:8000

---

## 2. API Endpoint

POST /validate

Request body example:
{
  "schema": {},
  "rules": [],
  "data": {}
}

Returns:
- validatedData (success)
- errors[] (validation or rule failure)
- "error": "Max evaluation depth reached"

---

## 3. How to Test

Valid case:
curl -X POST "http://127.0.0.1:8000/validate" -H "Content-Type: application/json" -d @samples/valid.json

Invalid case:
curl -X POST "http://127.0.0.1:8000/validate" -H "Content-Type: application/json" -d @samples/invalid.json

---

## 4. Project Structure
main.py
requirements.txt
README.md
ARCHITECTURE.md
samples/
  valid.json
  invalid.json
test_requests.sh
