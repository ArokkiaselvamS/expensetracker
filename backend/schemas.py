from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class CategoryOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    model_config = {"from_attributes": True}

class CompanyBase(BaseModel):
    name: str
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    tax_id: Optional[str] = None

class CompanyOut(CompanyBase):
    id: int
    created_at: Optional[datetime] = None
    model_config = {"from_attributes": True}

class InvoiceItemOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    quantity: Optional[float] = None
    unit: Optional[str] = None
    unit_price: Optional[float] = None
    total_price: Optional[float] = None
    category_id: Optional[int] = None
    category_rel: Optional[CategoryOut] = None
    model_config = {"from_attributes": True}

class InvoiceOut(BaseModel):
    id: int
    invoice_number: Optional[str] = None
    date: Optional[str] = None
    due_date: Optional[str] = None
    total_amount: Optional[float] = None
    subtotal: Optional[float] = None
    tax_amount: Optional[float] = None
    purpose: Optional[str] = None
    
    currency: Optional[str] = "USD"
    notes: Optional[str] = None
    payment_info: Optional[str] = None
    file_name: Optional[str] = None
    file_type: Optional[str] = None
    raw_text: Optional[str] = None
    created_at: Optional[datetime] = None
    company: Optional[CompanyOut] = None
    items: List[InvoiceItemOut] = []
    model_config = {"from_attributes": True}

class InvoiceListOut(BaseModel):
    id: int
    invoice_number: Optional[str] = None
    date: Optional[str] = None
    total_amount: Optional[float] = None
    purpose: Optional[str] = None
    currency: Optional[str] = "USD"
    file_name: Optional[str] = None
    created_at: Optional[datetime] = None
    company: Optional[CompanyOut] = None
    item_count: Optional[int] = 0
    model_config = {"from_attributes": True}
