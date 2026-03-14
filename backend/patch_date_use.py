from pathlib import Path
import re
p = Path("extractor.py")
txt = p.read_text()
if 'invoice_date = extract_date' not in txt:
    txt = txt.replace('\n    total = extract_total(text)\n\n    items = extract_line_items(lines)\n\n    return {\n\n        "company": company,\n\n        "invoice": {\n            "invoice_number": None,\n            "date": None,', '\n    total = extract_total(text)\n    invoice_date = extract_date(text)\n\n    items = extract_line_items(lines)\n\n    return {\n\n        "company": company,\n\n        "invoice": {\n            "invoice_number": None,\n            "date": invoice_date,')
p.write_text(txt)
