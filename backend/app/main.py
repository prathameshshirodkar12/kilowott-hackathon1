from datetime import datetime, timedelta, timezone
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.models import Activity, Customer, Order, User
from app.routers import assistant, auth, crm, integration

Base.metadata.create_all(bind=engine)
app = FastAPI(title=settings.app_name, version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",")], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(auth.router)
app.include_router(crm.router)
app.include_router(assistant.router)
app.include_router(integration.router)

def seed_demo():
    if not settings.demo_mode: return
    db = SessionLocal()
    try:
        if not db.query(User).filter_by(email=settings.demo_email).first():
            db.add(User(email=settings.demo_email, password_hash=hash_password(settings.demo_password)))
        if db.query(Customer).count():
            db.commit(); return
        now = datetime.now(timezone.utc)
        people = [
            ("Olivia", "Chen", "olivia.chen@example.com", "New York", 620, 4, 5),
            ("Noah", "Williams", "noah.w@example.com", "Austin", 240, 3, 20),
            ("Mia", "Patel", "mia.patel@example.com", "Seattle", 89, 1, 12),
            ("Liam", "Garcia", "liam.g@example.com", "Chicago", 155, 2, 150),
            ("Ava", "Johnson", "ava.j@example.com", "Boston", 49, 1, 2),
            ("Ethan", "Brown", "ethan.b@example.com", "Denver", 310, 3, 35),
            ("Sophia", "Kim", "sophia.k@example.com", "Portland", 120, 1, 210),
            ("Lucas", "Martin", "lucas.m@example.com", "Miami", 72, 1, 8),
        ]
        for first, last, email, city, total, count, days_ago in people:
            customer = Customer(first_name=first, last_name=last, email=email, city=city, phone="+1 555 0100", registered_at=now-timedelta(days=days_ago+20))
            db.add(customer); db.flush()
            for index in range(count):
                db.add(Order(number=f"DEMO-{customer.id}-{index+1}", status="pending" if customer.id == 3 and index == 0 else "completed", total=total/count, currency="USD", created_at=now-timedelta(days=days_ago+index*35), customer_id=customer.id))
        db.add(Activity(kind="customer", message="Demo workspace initialized with sample customers and orders."))
        db.commit()
    finally:
        db.close()

seed_demo()
