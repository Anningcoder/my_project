from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker

# ---------------- DATABASE ----------------
DATABASE_URL = "sqlite:///./risk.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    phish_clicks = Column(Integer)
    training_score = Column(Integer)
    mfa_enabled = Column(Boolean)
    risk_score = Column(Integer)
    risk_level = Column(String)

Base.metadata.create_all(bind=engine)

# ---------------- RISK ENGINE ----------------
def calculate_risk(phish_clicks, training_score, mfa_enabled):
    risk = 0
    risk += phish_clicks * 20
    if training_score < 70:
        risk += 20
    if not mfa_enabled:
        risk += 30
    if risk >= 60:
        level = "High"
    elif risk >= 30:
        level = "Medium"
    else:
        level = "Low"
    return risk, level

# ---------------- FASTAPI ----------------
app = FastAPI()
templates = Jinja2Templates(directory="templates")

# ---------------- DASHBOARD ----------------
@app.get("/dashboard", response_class=HTMLResponse)
@app.get("/dashboard/", response_class=HTMLResponse)
def dashboard(request: Request):
    db = SessionLocal()
    users = db.query(User).all()
    return templates.TemplateResponse("dashboard.html", {"request": request, "users": users})

# ---------------- ADD USER ----------------
@app.post("/add_user", response_class=HTMLResponse)
@app.post("/add_user/", response_class=HTMLResponse)
def add_user(
    name: str = Form(...),
    phish_clicks: int = Form(...),
    training_score: int = Form(...),
    mfa_enabled: str = Form(None)
):
    db = SessionLocal()
    mfa_bool = True if mfa_enabled == "on" else False
    risk_score, risk_level = calculate_risk(phish_clicks, training_score, mfa_bool)
    user = User(
        name=name,
        phish_clicks=phish_clicks,
        training_score=training_score,
        mfa_enabled=mfa_bool,
        risk_score=risk_score,
        risk_level=risk_level
    )
    db.add(user)
    db.commit()
    return RedirectResponse(url="/dashboard", status_code=303)

# ---------------- DELETE USER ----------------
@app.post("/delete_user/{user_id}")
def delete_user(user_id: int):
    db = SessionLocal()
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        db.delete(user)
        db.commit()
        return JSONResponse(content={"status": "success"})
    return JSONResponse(content={"status": "error", "message": "User not found"}, status_code=404)

# ---------------- EDIT USER ----------------
@app.get("/edit_user/{user_id}", response_class=HTMLResponse)
def edit_user_form(request: Request, user_id: int):
    db = SessionLocal()
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return RedirectResponse(url="/dashboard/")
    return templates.TemplateResponse("edit_user.html", {"request": request, "user": user})

@app.post("/edit_user/{user_id}", response_class=HTMLResponse)
def edit_user_post(
    user_id: int,
    name: str = Form(...),
    phish_clicks: int = Form(...),
    training_score: int = Form(...),
    mfa_enabled: str = Form(None)
):
    db = SessionLocal()
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.name = name
        user.phish_clicks = phish_clicks
        user.training_score = training_score
        user.mfa_enabled = True if mfa_enabled == "on" else False
        user.risk_score, user.risk_level = calculate_risk(user.phish_clicks, user.training_score, user.mfa_enabled)
        db.commit()
        db.refresh(user)
    return RedirectResponse(url="/dashboard", status_code=303)
