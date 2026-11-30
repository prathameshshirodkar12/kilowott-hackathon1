import os
from uuid import uuid4
os.environ["DATABASE_URL"]="sqlite:///./test_woocrm.db"
from fastapi.testclient import TestClient
from app.main import app
from app.core.database import SessionLocal
from app.models import Customer, Order, SyncState
from app.services import woo

client=TestClient(app)
TOKEN=None

def auth():
    global TOKEN
    if not TOKEN:
        r=client.post('/api/auth/login',json={'email':'admin@woocrm.ai','password':'DemoPass123!'})
        assert r.status_code==200, r.text
        TOKEN=r.json()['access_token']
    return {'Authorization':f'Bearer {TOKEN}'}

def test_authentication():
    assert client.get('/api/customers').status_code==401
    r=client.post('/api/auth/login',json={'email':'admin@woocrm.ai','password':'wrong-password'})
    assert r.status_code==401
    assert client.get('/api/auth/me',headers=auth()).status_code==200

def test_customer_crud_and_search():
    headers=auth();email='pytest.customer@example.com'
    made=client.post('/api/customers',headers=headers,json={'first_name':'Test','last_name':'Person','email':email,'city':'Toronto'})
    assert made.status_code==201, made.text
    customer=made.json();assert customer['segment'] in {'New Customers','Inactive Customers'}
    assert client.get('/api/customers?search=pytest.customer',headers=headers).json()[0]['email']==email
    update=client.put(f"/api/customers/{customer['id']}",headers=headers,json={'first_name':'Tessa','last_name':'Person','email':email,'city':'Ottawa','phone':'555'})
    assert update.status_code==200 and update.json()['city']=='Ottawa'
    assert client.delete(f"/api/customers/{customer['id']}",headers=headers).status_code==204
    assert client.get(f"/api/customers/{customer['id']}",headers=headers).status_code==404

def test_validation_duplicate_email():
    headers=auth();payload={'first_name':'A','last_name':'B','email':'olivia.chen@example.com'}
    assert client.post('/api/customers',headers=headers,json=payload).status_code==409
    assert client.post('/api/customers',headers=headers,json={'first_name':'A','last_name':'B','email':'bad'}).status_code==422

def test_dashboard_segments_orders_and_assistant_fallback():
    headers=auth();data=client.get('/api/dashboard',headers=headers).json()
    assert data['total_customers']>=8 and data['total_orders']>0
    assert sum(data['segments'].values())==data['total_customers']
    assert client.get('/api/orders',headers=headers).json()
    customer=client.get('/api/customers?search=olivia.chen',headers=headers).json()[0]
    result=client.post('/api/assistant',headers=headers,json={'customer_id':customer['id'],'prompt':'Summarize','action':'insight'})
    assert result.status_code==200
    assert result.json()['mode'] in {'rule_based_fallback','llm'}
    if result.json()['mode']=='rule_based_fallback': assert 'Rule-based' in result.json()['response']

def test_demo_sync_status_and_workflows():
    headers=auth()
    assert client.get('/api/integration/status',headers=headers).status_code==200
    generated=client.post('/api/workflows/generate',headers=headers).json()
    assert generated['created']>=0
    rows=client.get('/api/workflows',headers=headers).json()
    if rows:
        w=rows[0]
        assert client.put(f"/api/workflows/{w['id']}",headers=headers,json={'subject':'Updated','body':'Reviewed draft'}).status_code==200

def test_order_and_customer_sync_upserts(monkeypatch):
    marker=uuid4().hex[:10]
    wid=int(marker,16)
    customer_row={'id':wid,'email':f'{marker}@example.com','first_name':'Sync','last_name':'Test','billing':{'phone':'555','city':'Paris'}}
    order_row={'id':wid+1,'customer_id':wid,'number':str(wid+1),'status':'completed','total':'42.50','currency':'EUR','date_created':'2026-11-30T10:00:00Z','billing':{'email':customer_row['email']}}
    monkeypatch.setattr(woo,'fetch_all',lambda path:[customer_row] if path=='customers' else [order_row])
    db=SessionLocal()
    try:
        result=woo.sync(db)
        assert result['customers_added']==1 and result['orders_added']==1
        result=woo.sync(db)
        assert result['customers_added']==0 and result['orders_added']==0
        customer=db.query(Customer).filter_by(woo_id=wid).one()
        order=db.query(Order).filter_by(woo_id=wid+1).one()
        state=db.get(SyncState,1)
        assert order.customer_id==customer.id and float(order.total)==42.5
        assert state and state.last_sync and state.customers_seen==1 and state.orders_seen==1
    finally:
        db.query(Order).filter_by(woo_id=wid+1).delete()
        db.query(Customer).filter_by(woo_id=wid).delete()
        db.commit();db.close()

