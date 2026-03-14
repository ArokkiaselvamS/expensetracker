import io
import re
from datetime import datetime
from typing import Optional, List, Dict, Any

import pdfplumber
import pytesseract
from PIL import Image, ImageEnhance, ImageFilter, ImageOps, ImageStat
from pdf2image import convert_from_bytes
import pillow_avif  # noqa: F401

# ================= TESSERACT PATH =================
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# ================= IMAGE PREPROCESS =================

def preprocess_image(image: Image.Image) -> Image.Image:
    # Ensure no transparency issues
    if image.mode in ("RGBA", "P"):
        image = image.convert("RGB")
    
    # Resize for better OCR (3x if small, otherwise maintain 300+ DPI feel)
    w, h = image.size
    scale = 3 if w < 1000 else 2
    image = image.resize((w * scale, h * scale), Image.Resampling.LANCZOS)
    
    # Grayscale
    image = image.convert("L")
    
    # Auto-contrast & Sharpness
    image = ImageOps.autocontrast(image)
    image = ImageEnhance.Contrast(image).enhance(1.5)
    image = ImageEnhance.Sharpness(image).enhance(1.5)
    
    # Check if we should invert (white text on dark background)
    stat = ImageStat.Stat(image)
    if stat.mean[0] < 120:
        image = ImageOps.invert(image)
        print("DEBUG: Image inverted for OCR")
        
    return image


# ================= OCR =================

def ocr_image(image: Image.Image) -> str:
    try:
        proc_image = preprocess_image(image)
        
        # Multi-pass strategy to ensure we don't miss text
        # Pass 1: Standard Auto (PSM 3)
        text1 = pytesseract.image_to_string(proc_image, lang="eng", config="--oem 3 --psm 3")
        
        # Pass 2: Sparse/OSD (PSM 1) - Good for finding sparse amounts
        text2 = pytesseract.image_to_string(proc_image, lang="eng", config="--oem 3 --psm 1")
        
        # Pass 3: Dense (PSM 6) - Good for tables
        text3 = pytesseract.image_to_string(proc_image, lang="eng", config="--oem 3 --psm 6")
        
        # Merge results (Heuristic: take unique lines)
        all_lines = []
        for t in [text1, text2, text3]:
            for line in t.split("\n"):
                clean = line.strip()
                if clean and clean not in all_lines:
                    all_lines.append(clean)
        
        text = "\n".join(all_lines)
        
        # Log RAW text for debugging
        print("-" * 20 + " OCR START " + "-" * 20)
        print(text)
        print("-" * 20 + " OCR END   " + "-" * 20)
        return text
    except Exception as e:
        print("OCR failed:", e)
        return ""

# ================= PDF TEXT =================

def extract_text_from_pdf(file_bytes: bytes) -> List[str]:
    """Extract text from each page of a PDF separately."""
    page_texts: List[str] = []
    
    # 1. Try text extraction with pdfplumber per page
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            print(f"DEBUG: pdfplumber found {len(pdf.pages)} pages")
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                # Store even empty strings to maintain page indexing for OCR fallback
                page_texts.append(text or "")
    except Exception as e:
        print("pdfplumber failed:", e)

    # 2. Convert to images for OCR
    images: List[Image.Image] = []
    try:
        images = convert_from_bytes(file_bytes, dpi=300)
    except Exception as e:
        print("pdf2image failed (likely missing poppler):", e)

    # 3. If pdf2image failed, try pdfplumber to_image
    if not images:
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page in pdf.pages:
                    try:
                        # Higher resolution for better OCR
                        img = page.to_image(resolution=300).original
                        images.append(img)
                    except Exception as e:
                        print(f"pdfplumber to_image failed for page:", e)
        except Exception as e:
            print("pdfplumber fallback to_image failed:", e)

    # 4. Combine/Fallback: For each page, if text is poor, use OCR
    final_pages: List[str] = []
    
    # Use max length of what we found to ensure we cover all detected pages
    num_pages = max(len(page_texts), len(images))
    print(f"DEBUG: Total pages to process: {num_pages}")
    
    for i in range(num_pages):
        text = page_texts[i] if i < len(page_texts) else ""
        
        # If page text is very short or empty, try OCR on that specific page
        if len(text.strip()) < 30 and i < len(images):
            try:
                print(f"DEBUG: Page {i+1} has short text ({len(text)}), running OCR...")
                ocr_text = ocr_image(images[i])
                text = (text + "\n" + ocr_text).strip()
            except Exception as e:
                print(f"Page {i+1} OCR failed:", e)
        
        if text.strip():
            final_pages.append(text)
        else:
            print(f"DEBUG: Page {i+1} had no text even after OCR attempt.")
            
    return final_pages

# ================= DATE DETECTOR =================

def _fix_ocr_chars(text: str) -> str:
    """Fix common OCR character substitutions in numeric contexts."""
    # Replace O/o → 0, I/l → 1, S → 5 only when surrounded by digits or separators
    result = re.sub(r'(?<=[\d/\-\.])([OoIlSs])(?=[\d/\-\.])', lambda m: {'O':'0','o':'0','I':'1','l':'1','S':'5','s':'5'}[m.group()], text)
    result = re.sub(r'([OoIlSs])(?=[\d/\-\.])', lambda m: {'O':'0','o':'0','I':'1','l':'1','S':'5','s':'5'}[m.group()], result)
    return result


def extract_date(text: str) -> Optional[str]:
    # Try with fixed OCR chars too
    texts_to_try = [text, _fix_ocr_chars(text)]

    patterns = [
        r"\b\d{1,2}[/.\-]\d{1,2}[/.\-]\d{2,4}\b",
        r"\b\d{4}[/.\-]\d{1,2}[/.\-]\d{1,2}\b",
        r"\b[A-Za-z]{3,9}\s+\d{1,2},?\s+\d{2,4}\b",
        r"\b\d{1,2}\s+[A-Za-z]{3,9}\s+\d{2,4}\b",
        r"\b\d{1,2}-[A-Za-z]{3}-[0-9]{2,4}\b",
        r"\b\d{8}\b"  # YYYYMMDD
    ]

    date_formats = [
        "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y", "%m-%d-%Y",
        "%d/%m/%y", "%m/%d/%y", "%d-%m-%y", "%m-%d-%y",
        "%Y-%m-%d", "%Y.%m.%d", "%d.%m.%Y", "%d.%m.%y",
        "%b %d %Y", "%B %d %Y", "%b %d, %Y", "%B %d, %Y",
        "%d %b %Y", "%d %B %Y", "%d %b, %Y", "%d %B, %Y",
        "%d-%b-%Y", "%d-%b-%y", "%Y%m%d"
    ]

    for src_text in texts_to_try:
        candidates: List[str] = []
        for ptn in patterns:
            candidates.extend(re.findall(ptn, src_text, flags=re.IGNORECASE))

        for cand in candidates:
            cleaned = cand.replace(".", "-").replace("/", "-").replace(",", " ")
            for fmt in date_formats:
                try:
                    dt = datetime.strptime(cand, fmt)
                except Exception:
                    continue
                year = dt.year + 2000 if dt.year < 100 else dt.year
                dt = dt.replace(year=year)
                return dt.strftime("%Y-%m-%d")
            for fmt in date_formats:
                try:
                    dt = datetime.strptime(cleaned, fmt)
                except Exception:
                    continue
                year = dt.year + 2000 if dt.year < 100 else dt.year
                dt = dt.replace(year=year)
                return dt.strftime("%Y-%m-%d")
    return None

# ================= AMOUNT PARSER =================

def parse_amount(s: str) -> Optional[float]:
    if not s: return None
    # Remove everything except digits, dots, and commas
    clean = re.sub(r"[^\d.,]", "", str(s))
    
    # Handle multiple dots/commas (OCR noise like 180.00.00)
    # We keep the first dot if there are multiple, or use heuristics
    if clean.count(".") > 1:
        parts = clean.split(".")
        # If it looks like 123.45.00, we take 123.45
        clean = parts[0] + "." + parts[1]
    
    # Standard separator logic
    if "." in clean and "," in clean:
        if clean.find(",") < clean.find("."):
            clean = clean.replace(",", "")
        else:
            clean = clean.replace(".", "").replace(",", ".")
    elif "," in clean and clean.count(",") == 1 and len(clean.split(",")[1]) == 2:
        clean = clean.replace(",", ".")
    elif "," in clean:
        clean = clean.replace(",", "")
    
    try:
        return float(clean)
    except:
        m = re.search(r"\d+\.?\d*", clean)
        if m:
            return float(m.group())
    return None

# ================= TOTAL DETECTOR =================

def extract_total(text: str) -> Optional[float]:
    print(f"DEBUG: Starting extraction on text length {len(text)}")
    potential_totals = []
    
    # 1. Labelled patterns (High Priority)
    labelled_patterns = [
        r"(?:grand\s*)?total(?:[\s\S]{0,100})?([£$€₹¥]|USD|EUR|GBP|INR|RS\.?|S)?\s*([\d,]+(?:\.\d{1,2})?)\b",
        r"amount\s*(?:due|payable)(?:[\s\S]{0,100})?([£$€₹¥]|USD|EUR|GBP|INR|RS\.?|S)?\s*([\d,]+(?:\.\d{1,2})?)\b",
        r"balance\s*(?:due|payable)(?:[\s\S]{0,100})?([£$€₹¥]|USD|EUR|GBP|INR|RS\.?|S)?\s*([\d,]+(?:\.\d{1,2})?)\b",
        r"net\s*(?:amount|total)(?:[\s\S]{0,100})?([£$€₹¥]|USD|EUR|GBP|INR|RS\.?|S)?\s*([\d,]+(?:\.\d{1,2})?)\b",
        r"invoice\s*total(?:[\s\S]{0,100})?([£$€₹¥]|USD|EUR|GBP|INR|RS\.?|S)?\s*([\d,]+(?:\.\d{1,2})?)\b",
    ]
    for ptn in labelled_patterns:
        for m in re.finditer(ptn, text, re.IGNORECASE):
            val = parse_amount(m.group(2))
            if val is not None and 0.5 <= val < 1000000:
                ctx = text[max(0, m.start()-20):min(len(text), m.end()+20)].replace("\n", " ")
                potential_totals.append((val, 3, f"labelled: '{ctx}'"))

    # 2. Currency symbol match (Medium Priority)
    currency_pattern = r"(?:[£$€₹¥]|USD|EUR|GBP|INR|RS\.?)\s*([\d,]+(?:\.\d{0,2})?)\b"
    for m in re.finditer(currency_pattern, text, re.IGNORECASE):
        val = parse_amount(m.group(1))
        if val is not None and 1.0 <= val < 1000000:
            ctx = text[max(0, m.start()-20):min(len(text), m.end()+20)].replace("\n", " ")
            potential_totals.append((val, 2, f"currency: '{ctx}'"))

    # 3. Decimals anywhere (Low Priority)
    decimal_pattern = r"([\d,]+\.\d{2})\b"
    for m in re.finditer(decimal_pattern, text):
        val = parse_amount(m.group(1))
        if val and (val < 1900 or val > 2100) and 2.0 < val < 1000000:
            ctx = text[max(0, m.start()-20):min(len(text), m.end()+20)].replace("\n", " ")
            potential_totals.append((val, 1, f"decimal: '{ctx}'"))
    
    # Selection logic:
    if potential_totals:
        print("DEBUG: Candidates found:")
        for v, p, s in potential_totals:
            print(f"  - {v} (priority {p}, source {s})")
        
        # Filter out likely phone numbers
        def is_likely_phone(text_ctx):
            text_ctx = text_ctx.lower()
            if '+' in text_ctx: return True
            if any(x in text_ctx for x in ['tel', 'phone', 'mobile', 'call', 'www', '.com']): return True
            return False

        valid_totals = [t for t in potential_totals if not is_likely_phone(t[2])]
        if not valid_totals: valid_totals = potential_totals # Fallback if all look like phones? Risky.
        
        valid_totals.sort(key=lambda x: (x[1], x[0]), reverse=True)
        res = valid_totals[0][0]
        print(f"DEBUG: Selected result: {res}")
        return res
    
    # 4. Final desperate integer fallback (Latter half)
    half_idx = len(text)//2
    latter_half = text[half_idx:]
    fallback_candidates = []
    
    int_pattern = r"\b([\d,]{2,})\b"
    for m in re.finditer(int_pattern, latter_half):
        val = parse_amount(m.group(1))
        # Context check - use full text indexing!
        full_start = half_idx + m.start()
        full_end = half_idx + m.end()
        ctx = text[max(0, full_start-20):min(len(text), full_end+20)].lower()
        
        if any(x in ctx for x in ['+', 'tel', 'phone', 'mobile', 'call', 'www', '.com']):
            continue
            
        if val and (val < 1900 or val > 2100) and 10.0 < val < 1000000:
            fallback_candidates.append(val)
    
    if fallback_candidates:
        # If we have multiple integers, pick the max for "total"
        res = max(fallback_candidates)
        print(f"DEBUG: Fallback picked: {res}")
    return None

# ================= COMPANY DETECTOR =================

def _is_readable_line(line: str) -> bool:
    """Return True if the line looks like real text (not garbled OCR output)."""
    if not line:
        return False
    # Count alphanumeric chars
    alnum = sum(1 for c in line if c.isalnum())
    if len(line) == 0: return False
    # At least 40% should be alnum
    return (alnum / len(line)) >= 0.4


def extract_company(lines: List[str]) -> Dict[str, Optional[str]]:
    company = {
        "name": None,
        "address": None,
        "phone": None,
        "email": None,
        "website": None,
        "tax_id": None
    }
    # Only pick lines that look like real text for company name
    # Skip lines that are just "INVOICE", "BILL", etc.
    skip_names = ["invoice", "bill", "receipt", "statment", "quote", "tax invoice", "cash receipt", "cash memo"]
    readable = [
        l.strip() for l in lines[:15] 
        if l.strip() and _is_readable_line(l.strip()) and l.strip().lower() not in skip_names
    ]
    if readable:
        company["name"] = readable[0]

    full_text = "\n".join(lines)
    phone = re.search(r"(\+?\d[\d\s\-]{8,15})", full_text)
    if phone:
        company["phone"] = phone.group()

    email = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", full_text)
    if email:
        company["email"] = email.group()

    website = re.search(r"(www\.\S+|https?://\S+)", full_text)
    if website:
        company["website"] = website.group()

    return company

# ================= LINE ITEMS =================

def extract_line_items(lines: List[str]) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    pattern = re.compile(r"(.+?)\s+([\d,]+\.?\d+)$")
    skip_words = ["total", "tax", "gst", "subtotal", "amount", "grand", "invoice", "date"]

    for line in lines:
        line_lower = line.lower()
        if any(word in line_lower for word in skip_words):
            continue
        m = pattern.search(line)
        if m:
            name = m.group(1).strip()
            price = parse_amount(m.group(2))
            if name and price:
                items.append({
                    "name": name,
                    "description": None,
                    "quantity": 1,
                    "unit": "pcs",
                    "unit_price": price,
                    "total_price": price,
                    "category": "Other"
                })
    return items[:50]

# ================= PURPOSE DETECTOR =================

def extract_purpose(text: str, items: List[Dict[str, Any]]) -> str:
    text_lower = text.lower()
    if "restaurant" in text_lower or "food" in text_lower or "dining" in text_lower or "grill" in text_lower or "cafe" in text_lower:
        return "Food & Dining"
    if "grocer" in text_lower or "supermarket" in text_lower or "market" in text_lower or "mart" in text_lower:
        return "Groceries"
    if "travel" in text_lower or "taxi" in text_lower or "uber" in text_lower or "flight" in text_lower or "train" in text_lower:
        return "Travel & Transport"
    if "hotel" in text_lower or "inn" in text_lower or "resort" in text_lower:
        return "Accommodation"
    if "hardware" in text_lower or "wood" in text_lower or "carpenter" in text_lower or "plumbing" in text_lower or "repair" in text_lower:
        return "Repairs & Maintenance"
    if "medical" in text_lower or "pharmacy" in text_lower or "clinic" in text_lower or "hospital" in text_lower:
        return "Medical & Healthcare"
    if "software" in text_lower or "subscription" in text_lower or "cloud" in text_lower or "hosting" in text_lower:
        return "Software & Subscriptions"
    if "electronics" in text_lower or "computer" in text_lower or "laptop" in text_lower or "phone" in text_lower:
        return "Electronics"
        
    if items:
        # Use the first legitimate sounding item
        for item in items:
            name = item.get("name", "")
            if len(name) > 3 and not any(w in name.lower() for w in ["total", "tax", "subtotal", "amount", "qty"]):
                return f"Purchase of {name}"
                
    return "General Business Expense"

# ================= TEXT PARSER =================

def parse_bill_text(text: str, filename: str) -> Dict[str, Any]:
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    company = extract_company(lines)
    total = extract_total(text)
    invoice_date = extract_date(text)
    items = extract_line_items(lines)
    purpose = extract_purpose(text, items)

    return {
        "company": company,
        "invoice": {
            "invoice_number": None,
            "date": invoice_date,
            "due_date": None,
            "currency": "INR",
            "subtotal": None,
            "tax_amount": None,
            "total_amount": total,
            "purpose": purpose,
            "notes": None,
            "payment_info": None
        },
        "items": items
    }

# ================= FILE TYPE =================

def detect_file_type(file_bytes: bytes, filename: str) -> str:
    if file_bytes[:4] == b"%PDF":
        return "pdf"
    ext = filename.lower().split(".")[-1]
    if ext in ["jpg", "jpeg", "png", "webp", "gif", "bmp", "tiff", "avif", "heic"]:
        return "image"
    return "unknown"

# ================= MAIN PROCESS =================

def process_bill(file_bytes: bytes, filename: str, content_type: str) -> List[Dict[str, Any]]:
    """Process a file and return a list of extracted bill data (one per page/bill found)."""
    file_type = detect_file_type(file_bytes, filename)
    print("Processing:", filename)
    
    page_texts: List[str] = []

    try:
        if file_type == "pdf":
            page_texts = extract_text_from_pdf(file_bytes)
            print(f"DEBUG: PDF page_texts count: {len(page_texts)}")
        else:
            img = Image.open(io.BytesIO(file_bytes)).convert("RGB")
            ocr_res = ocr_image(img)
            if ocr_res:
                page_texts = [ocr_res]
                print("DEBUG: Image OCR success")
            else:
                print("DEBUG: Image OCR returned empty")
    except Exception as e:
        print("Image processing error:", e)
        return [{"error": f"Internal error during extraction: {str(e)}"}]

    if not page_texts:
        return [{"error": "No text could be extracted from the file."}]

    results = []
    
    # Splitter heuristic: if only one page but it looks like multiple bills
    if len(page_texts) == 1:
        text = page_texts[0]
        # Look for multiple instances of "INVOICE" or "RECEIPT" markers
        # If we find "INVOICE" far apart, split them
        markers = list(re.finditer(r"(?:INVOICE|RECEIPT|BILL|ACCOUNT|DATE:)", text, re.IGNORECASE))
        if len(markers) >= 3:
            # Try to split by these markers if they are reasonably spaced
            parts = []
            last_pos = 0
            for i in range(1, len(markers)):
                # If distance > 300 chars, consider it a new bill
                if markers[i].start() - last_pos > 300:
                    parts.append(text[last_pos:markers[i].start()])
                    last_pos = markers[i].start()
            parts.append(text[last_pos:])
            if len(parts) > 1:
                page_texts = parts
                print(f"DEBUG: Heuristic split 1 page into {len(parts)} bills")

    for i, text in enumerate(page_texts):
        print(f"DEBUG: Parsing page/bill {i+1}/{len(page_texts)} (length: {len(text)})")
        bill_data = parse_bill_text(text, filename)
        bill_data["raw_text"] = text
        bill_data["filename"] = filename
        
        # Add page info if multiple
        if len(page_texts) > 1:
            if bill_data["invoice"].get("notes"):
                bill_data["invoice"]["notes"] += f" (Page {i+1})"
            else:
                bill_data["invoice"]["notes"] = f"Extracted from Page {i+1}"
        
        results.append(bill_data)
        
    return results

