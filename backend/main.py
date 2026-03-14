from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from typing import Optional, List
import os
import traceback

from models import init_db, get_db, Company, Invoice, InvoiceItem, Category
from schemas import InvoiceOut, InvoiceListOut, CompanyOut, CategoryOut
from extractor import process_bill

app = FastAPI(title="Bill Extractor API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
@app.on_event("startup")
def startup():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok"}


# ===============================
# Upload Bill
# ===============================
@app.post("/upload", response_model=List[InvoiceOut])
async def upload_bill(file: UploadFile = File(...), db: Session = Depends(get_db)):

    try:
        file_bytes = await file.read()

        if len(file_bytes) > 20 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="File too large (max 20MB)")

        results = process_bill(file_bytes, file.filename, file.content_type)

        processed_invoices = []
        for result in results:
            if "error" in result:
                continue

            # ---------- COMPANY ----------
            company_data = result.get("company", {}) or {}
            company = None

            if company_data.get("name"):
                company = db.query(Company).filter(
                    Company.name == company_data["name"]
                ).first()

                if not company:
                    company = Company(
                        name=company_data.get("name"),
                        address=company_data.get("address"),
                        phone=company_data.get("phone"),
                        email=company_data.get("email"),
                        website=company_data.get("website"),
                        tax_id=company_data.get("tax_id"),
                    )
                    db.add(company)
                    db.flush()

            # ---------- INVOICE ----------
            inv_data = result.get("invoice", {}) or {}

            invoice = Invoice(
                invoice_number=inv_data.get("invoice_number"),
                date=inv_data.get("date"),
                due_date=inv_data.get("due_date"),
                total_amount=_to_float(inv_data.get("total_amount")),
                subtotal=_to_float(inv_data.get("subtotal")),
                tax_amount=_to_float(inv_data.get("tax_amount")),
                purpose=inv_data.get("purpose"),
                currency=inv_data.get("currency", "USD"),
                notes=inv_data.get("notes"),
                payment_info=inv_data.get("payment_info"),
                file_name=file.filename,
                file_type=file.content_type,
                raw_text=result.get("raw_text", ""),
                company_id=company.id if company else None,
            )

            db.add(invoice)
            db.flush()

            # ---------- ITEMS ----------
            for item_data in result.get("items", []):
                cat_name = item_data.get("category", "Other")

                category = db.query(Category).filter(
                    Category.name == cat_name
                ).first()

                if not category:
                    category = db.query(Category).filter(
                        Category.name == "Other"
                    ).first()

                item = InvoiceItem(
                    name=item_data.get("name", "Unknown Item"),
                    description=item_data.get("description"),
                    quantity=_to_float(item_data.get("quantity")),
                    unit=item_data.get("unit"),
                    unit_price=_to_float(item_data.get("unit_price")),
                    total_price=_to_float(item_data.get("total_price")),
                    category_id=category.id if category else None,
                    invoice_id=invoice.id,
                )
                db.add(item)

            processed_invoices.append(invoice)

        db.commit()
        for inv in processed_invoices:
            db.refresh(inv)

        resp_list = [InvoiceOut.model_validate(inv) for inv in processed_invoices]
        print(f"DEBUG: Returning {len(resp_list)} invoices.")
        return resp_list

    except HTTPException:
        raise

    except Exception as e:
        traceback.print_exc()
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Processing failed: {str(e)}"
        )


# ===============================
# List Invoices
# ===============================
@app.get("/invoices", response_model=List[InvoiceListOut])
def list_invoices(db: Session = Depends(get_db)):

    invoices = db.query(Invoice).order_by(
        Invoice.created_at.desc()
    ).all()

    result = []

    for inv in invoices:
        data = InvoiceListOut.model_validate(inv)
        data.item_count = len(inv.items)
        result.append(data)

    return result


# ===============================
# Single Invoice
# ===============================
@app.get("/invoices/{invoice_id}", response_model=InvoiceOut)
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):

    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id
    ).first()

    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    return InvoiceOut.model_validate(invoice)


# ===============================
# Delete Invoice
# ===============================
@app.delete("/invoices/{invoice_id}")
def delete_invoice(invoice_id: int, db: Session = Depends(get_db)):

    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id
    ).first()

    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    db.delete(invoice)
    db.commit()

    return {"message": "Invoice deleted"}


# ===============================
# Companies
# ===============================
@app.get("/companies", response_model=List[CompanyOut])
def list_companies(db: Session = Depends(get_db)):
    return db.query(Company).all()


# ===============================
# Categories
# ===============================
@app.get("/categories", response_model=List[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.query(Category).all()


# ===============================
# Stats
# ===============================
@app.get("/stats")
def get_stats(db: Session = Depends(get_db)):

    total_invoices = db.query(Invoice).count()
    total_companies = db.query(Company).count()
    total_items = db.query(InvoiceItem).count()

    amounts = [
        inv.total_amount for inv in db.query(Invoice).all()
        if inv.total_amount
    ]

    total_amount = sum(amounts) if amounts else 0

    return {
        "total_invoices": total_invoices,
        "total_companies": total_companies,
        "total_items": total_items,
        "total_amount": round(total_amount, 2),
    }


# ===============================
# Helper
# ===============================
def _to_float(val) -> Optional[float]:

    if val is None:
        return None

    try:
        return float(
            str(val).replace(",", "").replace("$", "").strip()
        )
    except:
        return None


# ===============================
# Serve React Frontend
# ===============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FRONTEND_BUILD = os.path.join(
    BASE_DIR,
    "..",
    "frontend",
    "build"
)

STATIC_DIR = os.path.join(FRONTEND_BUILD, "static")

if os.path.exists(FRONTEND_BUILD) and os.path.exists(STATIC_DIR):

    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    @app.get("/")
    def serve_root():
        return FileResponse(os.path.join(FRONTEND_BUILD, "index.html"))

else:
    print("⚠ React build folder not found. Backend running without frontend.")