import os, sqlite3, secrets
from datetime import datetime, timezone
from pathlib import Path
from fastapi import FastAPI, HTTPException, Header
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
DB = DATA / "itmanager360.db"
ADMIN_TOKEN = os.getenv("ITM360_ADMIN_TOKEN", "")
app = FastAPI(title="IT Manager 360 API", version="0.1.0")

def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

def init_db():
    with conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS tasks(
          id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, description TEXT DEFAULT '',
          assignee TEXT DEFAULT '', priority TEXT DEFAULT 'Średni', status TEXT DEFAULT 'Nowe',
          due_date TEXT DEFAULT '', estimate_hours REAL DEFAULT 0, actual_hours REAL DEFAULT 0,
          created_at TEXT NOT NULL, updated_at TEXT NOT NULL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS audit(
          id INTEGER PRIMARY KEY AUTOINCREMENT, event TEXT NOT NULL, entity TEXT NOT NULL,
          entity_id INTEGER, created_at TEXT NOT NULL)""")
        c.commit()

@app.on_event("startup")
def startup():
    init_db()

def audit(event, entity, entity_id=None):
    with conn() as c:
        c.execute("INSERT INTO audit(event,entity,entity_id,created_at) VALUES(?,?,?,?)",
                  (event, entity, entity_id, datetime.now(timezone.utc).isoformat()))
        c.commit()

def require_admin(token):
    if not ADMIN_TOKEN:
        raise HTTPException(503, "Administrator token is not configured on server")
    if not token or not secrets.compare_digest(token, ADMIN_TOKEN):
        raise HTTPException(401, "Invalid administrator token")

class TaskIn(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: str = ""
    assignee: str = ""
    priority: str = "Średni"
    status: str = "Nowe"
    due_date: str = ""
    estimate_hours: float = 0

class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    assignee: str | None = None
    priority: str | None = None
    status: str | None = None
    due_date: str | None = None
    estimate_hours: float | None = None
    actual_hours: float | None = None

@app.get("/api/health")
def health():
    return {"status":"ok","product":"IT Manager 360","version":"0.1.0"}

@app.get("/api/tasks")
def tasks():
    with conn() as c:
        return [dict(r) for r in c.execute("SELECT * FROM tasks ORDER BY id DESC")]

@app.post("/api/tasks")
def create_task(data: TaskIn, x_admin_token: str | None = Header(default=None)):
    require_admin(x_admin_token)
    now = datetime.now(timezone.utc).isoformat()
    with conn() as c:
        cur = c.execute("""INSERT INTO tasks(title,description,assignee,priority,status,due_date,estimate_hours,created_at,updated_at)
        VALUES(?,?,?,?,?,?,?,?,?)""", (data.title,data.description,data.assignee,data.priority,data.status,data.due_date,data.estimate_hours,now,now))
        task_id = cur.lastrowid
        c.commit()
    audit("create","task",task_id)
    return {"id":task_id,"message":"Task created"}

@app.patch("/api/tasks/{task_id}")
def update_task(task_id: int, data: TaskUpdate, x_admin_token: str | None = Header(default=None)):
    require_admin(x_admin_token)
    changes = {k:v for k,v in data.model_dump(exclude_unset=True).items()}
    if not changes: return {"message":"No changes"}
    changes["updated_at"] = datetime.now(timezone.utc).isoformat()
    with conn() as c:
        exists = c.execute("SELECT id FROM tasks WHERE id=?",(task_id,)).fetchone()
        if not exists: raise HTTPException(404,"Task not found")
        sql = "UPDATE tasks SET " + ",".join(f"{k}=?" for k in changes) + " WHERE id=?"
        c.execute(sql, list(changes.values())+[task_id]); c.commit()
    audit("update","task",task_id)
    return {"message":"Task updated"}

@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: int, x_admin_token: str | None = Header(default=None)):
    require_admin(x_admin_token)
    with conn() as c:
        cur=c.execute("DELETE FROM tasks WHERE id=?",(task_id,)); c.commit()
        if cur.rowcount == 0: raise HTTPException(404,"Task not found")
    audit("delete","task",task_id)
    return {"message":"Task deleted"}

@app.get("/api/stats")
def stats():
    with conn() as c:
        total=c.execute("SELECT COUNT(*) n FROM tasks").fetchone()["n"]
        completed=c.execute("SELECT COUNT(*) n FROM tasks WHERE status='Zakończone'").fetchone()["n"]
        overdue=c.execute("SELECT COUNT(*) n FROM tasks WHERE due_date<>'' AND due_date<date('now') AND status<>'Zakończone'").fetchone()["n"]
        active=c.execute("SELECT COUNT(*) n FROM tasks WHERE status IN ('Przydzielone','W realizacji')").fetchone()["n"]
    return {"total":total,"completed":completed,"overdue":overdue,"active":active}

@app.get("/api/audit")
def get_audit(x_admin_token: str | None = Header(default=None)):
    require_admin(x_admin_token)
    with conn() as c:
        return [dict(r) for r in c.execute("SELECT * FROM audit ORDER BY id DESC LIMIT 500")]

@app.get("/", response_class=HTMLResponse)
def home():
    return (ROOT / "index.html").read_text(encoding="utf-8")
