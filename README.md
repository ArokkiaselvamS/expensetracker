# 📋 BillScan — AI-Powered Bill & Invoice Extractor

A full-stack application that uses Claude AI (with OCR fallback) to extract structured data from any bill or invoice (PDF, PNG, JPEG) and display it in a modern web interface.

---

## ✨ Features

- **AI Extraction** — Claude AI vision model reads your bills and extracts all structured data
- **OCR Fallback** — pytesseract + pdfplumber for text-based PDFs
- **Auto-Categorization** — Line items classified into 15 categories (Food, Electronics, Services, etc.)
- **Full Database** — SQLite (dev) / PostgreSQL (prod) storage with filtering
- **Modern UI** — Dark-theme React dashboard with drag-and-drop upload
- **REST API** — Full FastAPI backend with filtering, search, and CRUD

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.x, FastAPI, SQLAlchemy, Pydantic |
| AI | Anthropic Claude (claude-sonnet-4) |
| OCR | pytesseract, pdfplumber, pdf2image |
| Frontend | React.js, custom CSS |
| Database | SQLite (dev), PostgreSQL (prod) |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- Tesseract OCR: `sudo apt install tesseract-ocr` (Linux) or `brew install tesseract` (macOS)
- Poppler: `sudo apt install poppler-utils` (Linux) or `brew install poppler` (macOS)
- An [Anthropic API key](https://console.anthropic.com)

### Setup

```bash
# 1. Clone the repository
git clone <repo-url>
cd bill-extractor

# 2. Set your API key
export ANTHROPIC_API_KEY=your_key_here

# 3. Run the start script
chmod +x start.sh
./start.sh
```

Open http://localhost:8000 in your browser.

### Manual Setup

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Frontend (separate terminal)
cd frontend
npm install
npm start  # Development: http://localhost:3000
# OR
npm run build  # Production build served by backend
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/upload` | Upload bill/invoice, returns extracted data |
| GET | `/invoices` | List all invoices (supports filters) |
| GET | `/invoices/{id}` | Get specific invoice details |
| DELETE | `/invoices/{id}` | Delete an invoice |
| GET | `/companies` | List all companies |
| GET | `/companies/{id}/invoices` | All invoices for a company |
| GET | `/categories` | List all categories |
| GET | `/stats` | Dashboard statistics |

### Filter Parameters for `GET /invoices`

| Param | Type | Example |
|---|---|---|
| `search` | string | `?search=Apple` |
| `category` | string | `?category=Electronics` |
| `date_from` | date | `?date_from=2024-01-01` |
| `date_to` | date | `?date_to=2024-12-31` |
| `min_amount` | float | `?min_amount=100` |
| `max_amount` | float | `?max_amount=5000` |

---

## 🗄 Database Schema

```
companies
  ├── id, name, address, phone, email, website, tax_id, created_at

invoices
  ├── id, invoice_number, date, due_date
  ├── total_amount, subtotal, tax_amount, currency
  ├── notes, payment_info, file_name, file_type, raw_text
  └── company_id → companies.id

invoice_items
  ├── id, name, description, quantity, unit
  ├── unit_price, total_price
  ├── category_id → categories.id
  └── invoice_id → invoices.id

categories
  └── id, name, description
```

---

## 📂 Project Structure

```
bill-extractor/
├── backend/
│   ├── main.py          # FastAPI app, endpoints
│   ├── models.py        # SQLAlchemy models
│   ├── schemas.py       # Pydantic schemas
│   ├── extractor.py     # AI/OCR extraction logic
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.js
│   │   ├── api.js       # Axios API client
│   │   ├── index.css    # Design system
│   │   └── components/
│   │       ├── Sidebar.js
│   │       ├── Dashboard.js
│   │       ├── UploadPage.js
│   │       ├── InvoicesPage.js
│   │       ├── InvoiceDetail.js
│   │       └── CompaniesPage.js
│   └── package.json
├── start.sh
└── README.md
```

---

## 🔧 Configuration

### Using PostgreSQL (Production)

In `backend/models.py`, change:
```python
DATABASE_URL = "postgresql://user:password@localhost/billscan"
```

And install: `pip install psycopg2-binary`

### Item Categories

15 built-in categories:
- Food & Beverages, Vegetables & Fruits, Electronics, Software & Services
- Professional Services, Office Supplies, Utilities, Transport & Logistics
- Healthcare, Clothing & Apparel, Home & Furniture, Telecommunications
- Marketing & Advertising, Maintenance & Repair, Other

---

## 📝 Supported File Formats

| Format | Method |
|---|---|
| PDF (text) | pdfplumber → Claude text parsing |
| PDF (scanned) | pdf2image + OCR → Claude vision |
| PNG / JPEG / WebP | Claude vision (direct) |

Max file size: **20MB**
