from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import current_user
from app.models import Activity, Customer, Order, User
from app.schemas.api import CustomerIn
from app.services.crm import customer_dict, dashboard, log

router = APIRouter(prefix="/api")

@router.get("/dashboard")
def get_dashboard(db: Session = Depends(get_db), _: User = Depends(current_user)):
    data = dashboard(db)
    data["activities"] = [{"id": a.id, "kind": a.kind, "message": a.message, "customer_id": a.customer_id, "created_at": a.created_at} for a in db.query(Activity).order_by(Activity.created_at.desc()).limit(8)]
    return data

@router.get("/customers")
def list_customers(search: str = "", segment: str = "", db: Session = Depends(get_db), _: User = Depends(current_user)):
    q = db.query(Customer)
    if search:
        q = q.filter(or_(Customer.first_name.ilike(f"%{search}%"), Customer.last_name.ilike(f"%{search}%"), Customer.email.ilike(f"%{search}%"), Customer.city.ilike(f"%{search}%")))
    rows = [customer_dict(c) for c in q.order_by(Customer.id.desc()).all()]
    return [c for c in rows if not segment or c["segment"] == segment]

@router.post("/customers", status_code=201)
def create_customer(data: CustomerIn, db: Session = Depends(get_db), _: User = Depends(current_user)):
    if db.query(Customer).filter_by(email=data.email.lower()).first():
        raise HTTPException(409, "A customer with that email already exists")
    values = data.model_dump(); values["email"] = data.email.lower()
    c = Customer(**values); db.add(c); db.flush()
    log(db, "customer_created", f"Added customer {c.first_name} {c.last_name}.", c.id)
    db.commit(); db.refresh(c)
    return customer_dict(c)

@router.get("/customers/{customer_id}")
def get_customer(customer_id: int, db: Session = Depends(get_db), _: User = Depends(current_user)):
    c = db.get(Customer, customer_id)
    if not c: raise HTTPException(404, "Customer not found")
    data = customer_dict(c)
    data["orders"] = [{"id": o.id, "number": o.number, "status": o.status, "total": float(o.total), "currency": o.currency, "created_at": o.created_at} for o in sorted(c.orders, key=lambda x: x.created_at, reverse=True)]
    return data

@router.put("/customers/{customer_id}")
def update_customer(customer_id: int, data: CustomerIn, db: Session = Depends(get_db), _: User = Depends(current_user)):
    c = db.get(Customer, customer_id)
    if not c: raise HTTPException(404, "Customer not found")
    duplicate = db.query(Customer).filter(Customer.email == data.email.lower(), Customer.id != customer_id).first()
    if duplicate: raise HTTPException(409, "A customer with that email already exists")
    for key, value in data.model_dump().items(): setattr(c, key, value)
    c.email = data.email.lower()
    log(db, "customer_updated", f"Updated customer {c.first_name} {c.last_name}.", c.id)
    db.commit(); db.refresh(c)
    return customer_dict(c)

@router.delete("/customers/{customer_id}", status_code=204)
def delete_customer(customer_id: int, db: Session = Depends(get_db), _: User = Depends(current_user)):
    c = db.get(Customer, customer_id)
    if not c: raise HTTPException(404, "Customer not found")
    log(db, "customer_deleted", f"Deleted customer {c.first_name} {c.last_name}.")
    db.delete(c); db.commit()

@router.get("/orders")
def list_orders(status: str = "", db: Session = Depends(get_db), _: User = Depends(current_user)):
    q = db.query(Order)
    if status: q = q.filter_by(status=status)
    return [{"id": o.id, "woo_id": o.woo_id, "customer_id": o.customer_id, "number": o.number, "status": o.status, "total": float(o.total), "currency": o.currency, "created_at": o.created_at, "customer_name": f"{o.customer.first_name} {o.customer.last_name}" if o.customer else None, "customer_email": o.customer.email if o.customer else None} for o in q.order_by(Order.created_at.desc()).all()]

@router.get("/activities")
def activities(db: Session = Depends(get_db), _: User = Depends(current_user)):
    return [{"id": a.id, "kind": a.kind, "message": a.message, "customer_id": a.customer_id, "created_at": a.created_at} for a in db.query(Activity).order_by(Activity.created_at.desc()).limit(100)]
