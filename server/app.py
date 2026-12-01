import os, secrets
from datetime import datetime, timezone, date
from pathlib import Path
from fastapi import FastAPI, HTTPException, Header
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, String, Integer, Float, DateTime, Text, select, func, and_
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
DATABASE_URL = os.getenv("ITM360_DATABASE_URL", f"sqlite:///{(DATA / 'itmanager360.db').as_posix()}")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, pool_pre_ping=True, connect_args=connect_args)
Session = sessionmaker(bind=engine, expire_on_commit=False)

class Base(DeclarativeBase): pass
class Task(Base):
    __tablename__ = "tasks"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    assignee: Mapped[str] = mapped_column(String(200), default="")
    priority: Mapped[str] = mapped_column(String(40), default="Średni")
    status: Mapped[str] = mapped_column(String(40), default="Nowe")
    due_date: Mapped[str] = mapped_column(String(10), default="")
    estimate_hours: Mapped[float] = mapped_column(Float, default=0)
    actual_hours: Mapped[float] = mapped_column(Float, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
class Audit(Base):
    __tablename__ = "audit"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event: Mapped[str] = mapped_column(String(80), nullable=False)
    entity: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

ADMIN_TOKEN = os.getenv("ITM360_ADMIN_TOKEN", "")
app = FastAPI(title="IT Manager 360 API", version="0.2.0")
@app.on_event("startup")
def startup(): Base.metadata.create_all(engine)

def require_admin(token):
    if not ADMIN_TOKEN: raise HTTPException(503, "Administrator token is not configured")
    if not token or not secrets.compare_digest(token, ADMIN_TOKEN): raise HTTPException(401, "Invalid administrator token")
def audit(event, entity, entity_id=None):
    with Session() as s:
        s.add(Audit(event=event, entity=entity, entity_id=entity_id)); s.commit()
def task_dict(t):
    return {k:getattr(t,k) for k in ["id","title","description","assignee","priority","status","due_date","estimate_hours","actual_hours","created_at","updated_at"]}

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
    return {"status":"ok","product":"IT Manager 360","version":"0.2.0","database":"connected"}
@app.get("/api/tasks")
def tasks():
    with Session() as s: return [task_dict(t) for t in s.scalars(select(Task).order_by(Task.id.desc())).all()]
@app.post("/api/tasks")
def create_task(data: TaskIn, x_admin_token: str | None = Header(default=None)):
    require_admin(x_admin_token)
    with Session() as s:
        t=Task(**data.model_dump()); s.add(t); s.commit(); s.refresh(t); tid=t.id
    audit("create","task",tid); return {"id":tid,"message":"Task created"}
@app.patch("/api/tasks/{task_id}")
def update_task(task_id: int, data: TaskUpdate, x_admin_token: str | None = Header(default=None)):
    require_admin(x_admin_token); changes=data.model_dump(exclude_unset=True)
    if not changes: return {"message":"No changes"}
    with Session() as s:
        t=s.get(Task,task_id)
        if not t: raise HTTPException(404,"Task not found")
        for k,v in changes.items(): setattr(t,k,v)
        t.updated_at=datetime.now(timezone.utc); s.commit()
    audit("update","task",task_id); return {"message":"Task updated"}
@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: int, x_admin_token: str | None = Header(default=None)):
    require_admin(x_admin_token)
    with Session() as s:
        t=s.get(Task,task_id)
        if not t: raise HTTPException(404,"Task not found")
        s.delete(t); s.commit()
    audit("delete","task",task_id); return {"message":"Task deleted"}
@app.get("/api/stats")
def stats():
    today=date.today().isoformat()
    with Session() as s:
        total=s.scalar(select(func.count()).select_from(Task)) or 0
        completed=s.scalar(select(func.count()).select_from(Task).where(Task.status=="Zakończone")) or 0
        overdue=s.scalar(select(func.count()).select_from(Task).where(and_(Task.due_date!="",Task.due_date<today,Task.status!="Zakończone"))) or 0
        active=s.scalar(select(func.count()).select_from(Task).where(Task.status.in_(["Przydzielone","W realizacji"]))) or 0
    return {"total":total,"completed":completed,"overdue":overdue,"active":active}
@app.get("/api/audit")
def get_audit(x_admin_token: str | None = Header(default=None)):
    require_admin(x_admin_token)
    with Session() as s:
        return [{"id":a.id,"event":a.event,"entity":a.entity,"entity_id":a.entity_id,"created_at":a.created_at} for a in s.scalars(select(Audit).order_by(Audit.id.desc()).limit(500)).all()]
@app.get("/", response_class=HTMLResponse)
def home(): return (ROOT/"index.html").read_text(encoding="utf-8")
