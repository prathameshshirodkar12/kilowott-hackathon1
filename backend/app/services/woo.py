from datetime import datetime, timezone
import httpx
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models import Customer, Order, SyncState
from app.services.crm import log

class WooError(Exception): pass

def configured(): return bool(settings.woo_url and settings.woo_consumer_key and settings.woo_consumer_secret)

def fetch_all(path: str):
    if not configured(): raise WooError("WooCommerce is not configured. Add server-side store credentials in .env.")
    base = settings.woo_url.rstrip("/") + "/wp-json/wc/v3/" + path
    rows=[]
    try:
        with httpx.Client(timeout=20, auth=(settings.woo_consumer_key,settings.woo_consumer_secret)) as client:
            for page in range(1, 101):
                response=client.get(base,params={"per_page":100,"page":page})
                response.raise_for_status(); batch=response.json()
                if not isinstance(batch,list): raise WooError("WooCommerce returned an unexpected response.")
                rows.extend(batch)
                if len(batch)<100: break
    except (httpx.HTTPError, ValueError) as exc: raise WooError(f"WooCommerce request failed: {type(exc).__name__}") from exc
    return rows

def sync(db: Session):
    customers = fetch_all("customers"); orders = fetch_all("orders")
    c_count=o_count=0
    for row in customers:
        email=(row.get("email") or "").lower().strip()
        if not email: continue
        c=db.query(Customer).filter((Customer.woo_id==row.get("id")) | (Customer.email==email)).first()
        if not c: c=Customer(email=email); db.add(c); c_count+=1
        c.woo_id=row.get("id"); c.email=email; c.first_name=row.get("first_name",""); c.last_name=row.get("last_name",""); c.phone=row.get("billing",{}).get("phone","") or ""; c.city=row.get("billing",{}).get("city","") or ""
    db.flush()
    for row in orders:
        wid=row.get("id"); existing=db.query(Order).filter_by(woo_id=wid).first()
        if not existing: existing=Order(woo_id=wid); db.add(existing); o_count+=1
        email=(row.get("billing",{}).get("email") or "").lower().strip()
        customer=db.query(Customer).filter((Customer.woo_id==row.get("customer_id")) | (Customer.email==email)).first() if email or row.get("customer_id") else None
        existing.customer_id=customer.id if customer else None; existing.number=str(row.get("number",wid)); existing.status=row.get("status","unknown")
        try: existing.total=float(row.get("total",0))
        except (ValueError,TypeError): existing.total=0
        existing.currency=row.get("currency","USD"); existing.created_at=datetime.fromisoformat(row["date_created"].replace("Z","+00:00")) if row.get("date_created") else datetime.utcnow()
    state=db.get(SyncState,1)
    if not state: state=SyncState(id=1);db.add(state)
    state.last_sync=datetime.now(timezone.utc);state.customers_seen=len(customers);state.orders_seen=len(orders)
    log(db,"sync",f"WooCommerce sync completed: {c_count} customers and {o_count} new orders."); db.commit()
    return {"customers_added":c_count,"orders_added":o_count,"customers_seen":len(customers),"orders_seen":len(orders)}
