import httpx
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models import Customer
from app.services.crm import customer_dict

def fallback(customer: Customer | None, prompt: str, action: str) -> str:
    if not customer: return "Rule-based fallback: Review the customer list and filter by Inactive Customers to identify re-engagement opportunities."
    data=customer_dict(customer); orders=sorted(customer.orders,key=lambda x:x.created_at,reverse=True)
    last=orders[0].created_at.strftime("%b %d, %Y") if orders else "no recorded order"
    if action=="email":
        return f"Rule-based draft for {customer.first_name}: Subject: A thank-you from us\n\nHi {customer.first_name},\n\nThanks for being part of our community. You have placed {data['total_orders']} order(s) with us. We would love to hear what you think of your experience.\n\nBest,\nThe team"
    if action=="retention": return f"Rule-based suggestion: {customer.first_name} is in the {data['segment']} segment, with {data['total_orders']} order(s) and ${data['total_spending']:.2f} spend. Last order: {last}. Consider a personal check-in or relevant product recommendation."
    return f"Rule-based summary: {customer.first_name} {customer.last_name} has {data['total_orders']} order(s), ${data['total_spending']:.2f} lifetime spend, segment {data['segment']}. Most recent order: {last}. Request: {prompt}"

def ask(db: Session, customer_id: int | None, prompt: str, action: str):
    customer=db.get(Customer,customer_id) if customer_id else None
    if not settings.llm_api_key:
        return {"response":fallback(customer,prompt,action),"mode":"rule_based_fallback","model":None}
    context=customer_dict(customer) if customer else {}
    orders=[{"status":o.status,"total":float(o.total),"date":o.created_at.isoformat()} for o in customer.orders] if customer else []
    try:
        with httpx.Client(timeout=30) as client:
            r=client.post(settings.llm_base_url.rstrip("/")+"/chat/completions",headers={"Authorization":f"Bearer {settings.llm_api_key}"},json={"model":settings.llm_model,"messages":[{"role":"system","content":"You are WooCRM AI. Use only the provided customer data. Do not invent facts. Draft emails for review; never send them."},{"role":"user","content":f"Action: {action}. Customer: {context}. Orders: {orders}. Request: {prompt}"}],"temperature":0.4})
            r.raise_for_status(); text=r.json()["choices"][0]["message"]["content"]
        return {"response":text,"mode":"llm","model":settings.llm_model}
    except (httpx.HTTPError,KeyError,IndexError,ValueError):
        return {"response":fallback(customer,prompt,action),"mode":"rule_based_fallback","model":None,"notice":"LLM request failed; showing rule-based output."}
