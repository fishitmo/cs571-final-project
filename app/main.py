from contextlib import asynccontextmanager
from time import perf_counter

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Task, User
from app.schemas import TaskCreate, TaskOut, TaskStatus, UserCreate, UserOut
from app.settings import settings

REQUESTS = Counter("http_requests_total", "Number of HTTP requests", ["method", "route", "status"])
HTTP_ERRORS = Counter("http_errors_total", "Number of HTTP error responses", ["method", "route", "status"])
REQUEST_DURATION = Histogram(
    "http_request_duration_seconds", "HTTP request duration in seconds", ["method", "route"]
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.auto_create_tables:
        Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Cloud Native Task API", version="0.1.0", lifespan=lifespan)


@app.middleware("http")
async def collect_request_metrics(request: Request, call_next):
    start = perf_counter()
    response_status = "500"
    try:
        response = await call_next(request)
        response_status = str(response.status_code)
        return response
    finally:
        if request.url.path != "/metrics":
            route = request.scope.get("route")
            route_label = getattr(route, "path", "unmatched")
            REQUESTS.labels(method=request.method, route=route_label, status=response_status).inc()
            if int(response_status) >= 400:
                HTTP_ERRORS.labels(method=request.method, route=route_label, status=response_status).inc()
            REQUEST_DURATION.labels(method=request.method, route=route_label).observe(perf_counter() - start)


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}


@app.get("/metrics", include_in_schema=False)
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED, tags=["users"])
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    user = User(email=str(payload.email), display_name=payload.display_name)
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        ) from None
    db.refresh(user)
    return user


@app.get("/users", response_model=list[UserOut], tags=["users"])
def list_users(limit: int = Query(default=50, ge=1, le=100), db: Session = Depends(get_db)):
    return list(db.scalars(select(User).order_by(User.id).limit(limit)).all())


@app.get("/users/{user_id}", response_model=UserOut, tags=["users"])
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.post(
    "/users/{user_id}/tasks",
    response_model=TaskOut,
    status_code=status.HTTP_201_CREATED,
    tags=["tasks"],
)
def create_task(user_id: int, payload: TaskCreate, db: Session = Depends(get_db)):
    if db.get(User, user_id) is None:
        raise HTTPException(status_code=404, detail="User not found")
    task = Task(user_id=user_id, **payload.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@app.get("/users/{user_id}/tasks", response_model=list[TaskOut], tags=["tasks"])
def list_user_tasks(
    user_id: int,
    task_status: TaskStatus | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
):
    if db.get(User, user_id) is None:
        raise HTTPException(status_code=404, detail="User not found")
    statement = select(Task).where(Task.user_id == user_id)
    if task_status is not None:
        statement = statement.where(Task.status == task_status)
    return list(db.scalars(statement.order_by(Task.id)).all())
