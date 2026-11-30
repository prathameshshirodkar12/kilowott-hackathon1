from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.core.deps import current_user
from app.models import SyncState, User
from app.schemas.api import ConfigIn
from app.services.woo import WooError, configured, sync

router = APIRouter(prefix="/api")

@router.get("/integration/status")
def integration_status(db: Session = Depends(get_db), _: User = Depends(current_user)):
    state = db.get(SyncState, 1)
    return {"configured": configured(), "store_url": settings.woo_url or "", "last_sync": state.last_sync if state else None, "customers_seen": state.customers_seen if state else 0, "orders_seen": state.orders_seen if state else 0, "demo_mode": settings.demo_mode, "credentials_source": "environment"}

@router.put("/integration/config")
def configure_integration(data: ConfigIn, _: User = Depends(current_user)):
    return {"configured": bool(data.store_url and data.consumer_key and data.consumer_secret), "message": "Set WooCommerce credentials in backend/.env and restart the API. Secrets are not stored by this endpoint."}

@router.post("/integration/sync")
def sync_woo(db: Session = Depends(get_db), _: User = Depends(current_user)):
    try: return {"status": "success", **sync(db)}
    except WooError as exc: raise HTTPException(502, str(exc))

@router.get("/settings")
def get_settings(_: User = Depends(current_user)):
    return {"demo_mode": settings.demo_mode, "ai_configured": bool(settings.llm_api_key), "ai_model": settings.llm_model if settings.llm_api_key else None, "high_value_threshold": settings.high_value_threshold, "inactive_days": settings.inactive_days, "account_email": settings.demo_email}
