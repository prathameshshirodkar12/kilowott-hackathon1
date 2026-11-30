from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import current_user
from app.models import Customer, User, Workflow
from app.schemas.api import AskIn, WorkflowEdit
from app.services.assistant import ask
from app.services.crm import log, segment_customer

router = APIRouter(prefix="/api")

@router.post("/assistant")
def assistant(data: AskIn, db: Session = Depends(get_db), _: User = Depends(current_user)):
    if data.customer_id and not db.get(Customer, data.customer_id): raise HTTPException(404, "Customer not found")
    result = ask(db, data.customer_id, data.prompt, data.action)
    log(db, "ai_draft" if data.action == "email" else "ai_assistant", f"Assistant {data.action} prepared ({result['mode']}).", data.customer_id)
    db.commit()
    return result

@router.get("/workflows")
def workflows(db: Session = Depends(get_db), _: User = Depends(current_user)):
    rows = db.query(Workflow).order_by(Workflow.created_at.desc()).all()
    return [{"id": w.id, "customer_id": w.customer_id, "trigger": w.trigger, "subject": w.subject, "body": w.body, "status": w.status, "created_at": w.created_at, "customer_name": f"{w.customer.first_name} {w.customer.last_name}"} for w in rows]

@router.post("/workflows/generate")
def generate_workflows(db: Session = Depends(get_db), _: User = Depends(current_user)):
    created = []
    for c in db.query(Customer).all():
        trigger = "inactive_reengagement" if segment_customer(c) == "Inactive Customers" else "welcome" if not c.orders else "pending_order" if any(o.status in {"pending", "on-hold"} for o in c.orders) else None
        if not trigger or db.query(Workflow).filter_by(customer_id=c.id, trigger=trigger, status="needs_review").first(): continue
        subject = "We would love to hear from you" if trigger.startswith("inactive") else "Welcome to our community" if trigger == "welcome" else "A quick update about your order"
        copy = "We miss you and would love to help with your next order." if trigger.startswith("inactive") else "Thanks for joining us. We are glad you are here." if trigger == "welcome" else "Your order is awaiting attention. Please let us know if you need help."
        w = Workflow(customer_id=c.id, trigger=trigger, subject=subject, body=f"Hi {c.first_name},\n\n{copy}\n\nBest,\nThe team")
        db.add(w); created.append(w)
        log(db, "workflow_created", f"Created {trigger.replace('_', ' ')} draft for {c.first_name}.", c.id)
    db.commit()
    return {"created": len(created)}

@router.put("/workflows/{workflow_id}")
def edit_workflow(workflow_id: int, data: WorkflowEdit, db: Session = Depends(get_db), _: User = Depends(current_user)):
    w = db.get(Workflow, workflow_id)
    if not w: raise HTTPException(404, "Workflow draft not found")
    w.subject = data.subject; w.body = data.body
    log(db, "workflow_updated", f"Edited workflow draft {w.id}.", w.customer_id)
    db.commit()
    return {"id": w.id, "subject": w.subject, "body": w.body, "status": w.status}

@router.post("/workflows/{workflow_id}/approve")
def approve_workflow(workflow_id: int, db: Session = Depends(get_db), _: User = Depends(current_user)):
    w = db.get(Workflow, workflow_id)
    if not w: raise HTTPException(404, "Workflow draft not found")
    w.status = "approved"
    log(db, "workflow_approved", f"Approved email draft for {w.customer.first_name}; no email was sent.", w.customer_id)
    db.commit()
    return {"status": w.status, "sent": False}
