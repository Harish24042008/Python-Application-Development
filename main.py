"""Task Manager REST API."""
import secrets
import sqlite3
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Response

from .auth import current_user, hash_password, hash_token
from .database import get_db, init_db
from .schemas import TaskIn, TaskOut, Token, UserIn


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Task Manager API", version="1.0.0", lifespan=lifespan)


@app.post("/register", status_code=201, tags=["auth"])
def register(user: UserIn, db: sqlite3.Connection = Depends(get_db)):
    """Create a new account."""
    salt = secrets.token_hex(16)
    try:
        db.execute("INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)",
                   (user.username, hash_password(user.password, salt), salt))
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Username already taken")
    db.commit()
    return {"message": "User registered"}


@app.post("/login", response_model=Token, tags=["auth"])
def login(user: UserIn, db: sqlite3.Connection = Depends(get_db)):
    """Check the password and issue a new token."""
    row = db.execute("SELECT * FROM users WHERE username = ?", (user.username,)).fetchone()
    if not row or not secrets.compare_digest(
            row["password_hash"], hash_password(user.password, row["salt"])):
        raise HTTPException(401, "Wrong username or password")
    token = secrets.token_urlsafe(32)
    db.execute("UPDATE users SET token_hash = ? WHERE id = ?", (hash_token(token), row["id"]))
    db.commit()
    return Token(access_token=token)


def fetch_task(db, task_id: int, owner: int):
    row = db.execute("SELECT * FROM tasks WHERE id = ? AND owner_id = ?",
                     (task_id, owner)).fetchone()
    if row is None:
        raise HTTPException(404, "Task not found")
    return dict(row)


@app.post("/tasks", response_model=TaskOut, status_code=201, tags=["tasks"])
def create_task(task: TaskIn, owner: int = Depends(current_user),
                db: sqlite3.Connection = Depends(get_db)):
    cur = db.execute("INSERT INTO tasks (owner_id, title, description, done) VALUES (?, ?, ?, ?)",
                     (owner, task.title, task.description, task.done))
    db.commit()
    return fetch_task(db, cur.lastrowid, owner)


@app.get("/tasks", response_model=list[TaskOut], tags=["tasks"])
def list_tasks(done: bool | None = None, owner: int = Depends(current_user),
               db: sqlite3.Connection = Depends(get_db)):
    sql, args = "SELECT * FROM tasks WHERE owner_id = ?", [owner]
    if done is not None:
        sql, args = sql + " AND done = ?", args + [done]
    return [dict(r) for r in db.execute(sql + " ORDER BY id", args)]


@app.get("/tasks/{task_id}", response_model=TaskOut, tags=["tasks"])
def get_task(task_id: int, owner: int = Depends(current_user),
             db: sqlite3.Connection = Depends(get_db)):
    return fetch_task(db, task_id, owner)


@app.put("/tasks/{task_id}", response_model=TaskOut, tags=["tasks"])
def update_task(task_id: int, task: TaskIn, owner: int = Depends(current_user),
                db: sqlite3.Connection = Depends(get_db)):
    fetch_task(db, task_id, owner)
    db.execute("UPDATE tasks SET title = ?, description = ?, done = ? WHERE id = ? AND owner_id = ?",
               (task.title, task.description, task.done, task_id, owner))
    db.commit()
    return fetch_task(db, task_id, owner)


@app.delete("/tasks/{task_id}", status_code=204, tags=["tasks"])
def delete_task(task_id: int, owner: int = Depends(current_user),
                db: sqlite3.Connection = Depends(get_db)):
    fetch_task(db, task_id, owner)
    db.execute("DELETE FROM tasks WHERE id = ? AND owner_id = ?", (task_id, owner))
    db.commit()
    return Response(status_code=204)
