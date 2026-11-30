from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
class TokenOut(BaseModel): access_token: str; token_type: str = "bearer"
class CustomerIn(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    phone: str = Field(default="", max_length=50)
    city: str = Field(default="", max_length=120)
class CustomerOut(CustomerIn):
    id: int; registered_at: datetime; total_orders: int = 0; total_spending: float = 0; segment: str = "New Customers"
    model_config = ConfigDict(from_attributes=True)
class OrderOut(BaseModel):
    id: int; woo_id: int | None; customer_id: int | None; number: str; status: str; total: float; currency: str; created_at: datetime
    customer_name: str | None = None; customer_email: str | None = None
class ActivityOut(BaseModel): id: int; kind: str; message: str; customer_id: int | None; created_at: datetime
class WorkflowOut(BaseModel): id: int; customer_id: int; trigger: str; subject: str; body: str; status: str; created_at: datetime; customer_name: str | None = None
class WorkflowEdit(BaseModel): subject: str = Field(min_length=1,max_length=255); body: str = Field(min_length=1,max_length=10000)
class AskIn(BaseModel): customer_id: int | None = None; prompt: str = Field(min_length=1,max_length=1000); action: str = "insight"
class ConfigIn(BaseModel): store_url: str = ""; consumer_key: str = ""; consumer_secret: str = ""
