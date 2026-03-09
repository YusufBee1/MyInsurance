from fastapi import FastAPI, UploadFile, Form, Request, Depends
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import database
import utils
from apscheduler.schedulers.background import BackgroundScheduler
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()
templates = Jinja2Templates(directory="templates")

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

scheduler = BackgroundScheduler()
scheduler.start()

def check_renewals():
    db = database.SessionLocal()
    target_date = datetime.now().date() + timedelta(days=20)
    policies = db.query(database.UserPolicy).filter(database.UserPolicy.renewal_date == target_date).all()
    for policy in policies:
        print(f"BULLSEYE: {policy.email} is 20 days out. Alerting agents.")
    db.close()

scheduler.add_job(check_renewals, 'cron', hour=8)

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/upload")
async def upload_policy(email: str = Form(...), file: UploadFile = Form(...), db: Session = Depends(get_db)):
    content = await file.read()
    date_str = utils.parse_pdf_in_memory(content)
    
    if not date_str:
        return {"error": "No date found. Was that a real PDF?"}
    
    try:
        renewal_date = datetime.strptime(date_str.replace('-', '/'), "%m/%d/%Y").date()
    except ValueError:
        renewal_date = datetime.now().date() + timedelta(days=180)
    
    token = utils.generate_magic_link_token()
    db_user = db.query(database.UserPolicy).filter(database.UserPolicy.email == email).first()
    
    if db_user:
        db_user.renewal_date = renewal_date
        db_user.magic_token = token
    else:
        db_user = database.UserPolicy(email=email, renewal_date=renewal_date, magic_token=token)
        db.add(db_user)
    
    db.commit()
    utils.send_magic_link(email, token)
    return {"status": "Shredded. Check your email."}

@app.get("/auth/{token}", response_class=HTMLResponse)
async def auth_magic_link(request: Request, token: str, db: Session = Depends(get_db)):
    user = db.query(database.UserPolicy).filter(database.UserPolicy.magic_token == token).first()
    if not user:
        return {"error": "Link dead or expired."}
    
    days_left = (user.renewal_date - datetime.now().date()).days
    return templates.TemplateResponse("dashboard.html", {"request": request, "email": user.email, "days": days_left})pip install -r requirements.txt