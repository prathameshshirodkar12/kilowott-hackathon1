from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.core.deps import current_user
from app.core.security import create_access_token, verify_password
from app.models import User
from app.schemas.api import LoginIn

router = APIRouter(prefix="/api")

@router.get("/health")
def health():
    return {"status": "ok", "demo_mode": settings.demo_mode}

@router.post("/auth/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(email=data.email.lower()).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password")
    return {"access_token": create_access_token(user.email), "token_type": "bearer", "email": user.email}

@router.get("/auth/me")
def me(user: User = Depends(current_user)):
    return {"email": user.email}
