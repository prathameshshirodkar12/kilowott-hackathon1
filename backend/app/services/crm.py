from datetime import datetime, timedelta, timezone
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models import Activity, Customer, Order

def segment_customer(customer: Customer, now: datetime | None = None) -> str:
    now = now or datetime.now(timezone.utc)
    orders = customer.orders
    spend = sum(float(o.total or 0) for o in orders)
    last = max((o.created_at for o in orders), default=None)
    if spend >= settings.high_value_threshold: return "High-Value Customers"
    reference = last or customer.registered_at
    if reference and (now - reference.replace(tzinfo=timezone.utc) if reference.tzinfo is None else now-reference).days >= settings.inactive_days: return "Inactive Customers"
    if len(orders) >= 2: return "Regular Customers"
    return "New Customers"

def customer_dict(c: Customer):
    return {"id": c.id, "first_name": c.first_name, "last_name": c.last_name, "email": c.email, "phone": c.phone, "city": c.city,
            "registered_at": c.registered_at, "total_orders": len(c.orders), "total_spending": sum(float(o.total or 0) for o in c.orders), "segment": segment_customer(c)}

def log(db: Session, kind: str, message: str, customer_id: int | None = None):
    db.add(Activity(kind=kind, message=message, customer_id=customer_id))

def dashboard(db: Session):
    customers = db.query(Customer).all(); orders = db.query(Order).all()
    pending = sum(o.status in {"pending", "on-hold", "processing"} for o in orders)
    repeat = sum(len(c.orders) > 1 for c in customers)
    rev_by_month = {}
    for o in orders:
        key = o.created_at.strftime("%b")
        rev_by_month.setdefault(key, {"month": key, "revenue": 0.0, "orders": 0})
        rev_by_month[key]["revenue"] += float(o.total or 0); rev_by_month[key]["orders"] += 1
    segs = {name: 0 for name in ["New Customers", "Regular Customers", "High-Value Customers", "Inactive Customers"]}
    for c in customers: segs[segment_customer(c)] += 1
    return {"total_customers": len(customers), "total_orders": len(orders), "total_revenue": sum(float(o.total or 0) for o in orders), "repeat_customers": repeat,
            "pending_orders": pending, "segments": segs, "sales": list(rev_by_month.values())[-8:]}
