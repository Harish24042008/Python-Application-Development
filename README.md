# Task Manager REST API

FastAPI + SQLite API with token authentication, validation and tests.

## Run
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Interactive docs: http://127.0.0.1:8000/docs

## Test
```bash
python -m pytest -v
```

## Endpoints
| Method | Path | Auth | Purpose | Success |
|---|---|---|---|---|
| POST | /register | No | Create account | 201 |
| POST | /login | No | Get bearer token | 200 |
| POST | /tasks | Yes | Create task | 201 |
| GET | /tasks?done=true | Yes | List tasks (filter optional) | 200 |
| GET | /tasks/{id} | Yes | Read one task | 200 |
| PUT | /tasks/{id} | Yes | Replace task | 200 |
| DELETE | /tasks/{id} | Yes | Delete task | 204 |

Errors: 401 bad or missing token, 404 not found, 409 username taken, 422 invalid input.

## Example
```bash
curl -X POST http://127.0.0.1:8000/register -H "Content-Type: application/json" -d '{"username":"harish","password":"secret123"}'
curl -X POST http://127.0.0.1:8000/login -H "Content-Type: application/json" -d '{"username":"harish","password":"secret123"}'
curl -X POST http://127.0.0.1:8000/tasks -H "Authorization: Bearer <token>" -H "Content-Type: application/json" -d '{"title":"Learn FastAPI"}'
```
In `/docs`, click **Authorize** and paste the token.
