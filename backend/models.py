from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, create_engine
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from datetime import datetime

Base = declarative_base()

class Category(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=True)
    items = relationship("InvoiceItem", back_populates="category_rel")

class Company(Base):
    __tablename__ = "companies"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    address = Column(Text, nullable=True)
    phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    website = Column(String, nullable=True)
    tax_id = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    invoices = relationship("Invoice", back_populates="company")

class Invoice(Base):
    __tablename__ = "invoices"
    id = Column(Integer, primary_key=True, index=True)
    invoice_number = Column(String, nullable=True)
    date = Column(String, nullable=True)
    due_date = Column(String, nullable=True)
    total_amount = Column(Float, nullable=True)
    subtotal = Column(Float, nullable=True)
    tax_amount = Column(Float, nullable=True)
    purpose = Column(String, nullable=True)
    currency = Column(String, default="USD")
    notes = Column(Text, nullable=True)
    payment_info = Column(Text, nullable=True)
    file_name = Column(String, nullable=True)
    file_type = Column(String, nullable=True)
    raw_text = Column(Text, nullable=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    company = relationship("Company", back_populates="invoices")
    items = relationship("InvoiceItem", back_populates="invoice", cascade="all, delete-orphan")

class InvoiceItem(Base):
    __tablename__ = "invoice_items"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    quantity = Column(Float, nullable=True)
    unit_price = Column(Float, nullable=True)
    total_price = Column(Float, nullable=True)
    unit = Column(String, nullable=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id"), nullable=False)
    invoice = relationship("Invoice", back_populates="items")
    category_rel = relationship("Category", back_populates="items")

# DB Setup
DATABASE_URL = "sqlite:///./bills.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    Base.metadata.create_all(bind=engine)
    # Seed default categories
    db = SessionLocal()
    default_categories = [
        ("Food & Beverages", "Food, drinks, groceries"),
        ("Vegetables & Fruits", "Fresh produce"),
        ("Electronics", "Electronic devices and accessories"),
        ("Software & Services", "Software licenses, subscriptions, digital services"),
        ("Professional Services", "Consulting, legal, accounting"),
        ("Office Supplies", "Stationery, paper, office materials"),
        ("Utilities", "Electricity, water, internet"),
        ("Transport & Logistics", "Shipping, delivery, travel"),
        ("Healthcare", "Medical, pharmacy, health"),
        ("Clothing & Apparel", "Clothes, shoes, accessories"),
        ("Home & Furniture", "Furniture, appliances, home decor"),
        ("Telecommunications", "Phone, internet, communication"),
        ("Marketing & Advertising", "Marketing, ads, promotions"),
        ("Maintenance & Repair", "Repairs, maintenance services"),
        ("Other", "Uncategorized items"),
    ]
    for name, desc in default_categories:
        if not db.query(Category).filter(Category.name == name).first():
            db.add(Category(name=name, description=desc))
    db.commit()
    db.close()
