from pathlib import Path
import re
from datetime import datetime

p = Path('extractor.py')
text = p.read_text()

if 'from datetime import datetime' not in text:
    text = text.replace('import io\nfrom typing import Optional', 'import io\nfrom datetime import datetime\nfrom typing: Optional')

marker = '\n# ================= AMOUNT PARSER =================\n'
if '# ================= DATE DETECTOR =================' not in text:
    func = '''\n\n# ================= DATE DETECTOR =================\n\ndef extract_date(text: str):\n\n    patterns = [\n        r"\\d{1,2}[/-]\\d{1,2}[/-]\\d{2,4}",\n        r"\\d{4}[.-]\\d{1,2}[.-]\\d{1,2}",\n        r"[A-Za-z]{3,9}\\s+\\d{1,2},?\\s+\\d{2,4}"\n    ]\n\n    date_formats = [\n        "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y", "%m-%d-%Y",\n        "%d/%m/%y", "%m/%d/%y", "%d-%m-%y", "%m-%d-%y",\n        "%Y-%m-%d", "%Y.%m.%d",\n        "%b %d %Y", "%B %d %Y", "%b %d, %Y", "%B %d, %Y",\n        "%d %b %Y", "%d %B %Y", "%d %b, %Y", "%d %B, %Y"\n    ]\n\n    candidates = []\n    for ptn in patterns:\n        candidates.extend(re.findall(ptn, text, flags=re.IGNORECASE))\n\n    for cand in candidates:\n        cleaned = cand.replace(".", "-").replace("/", "-").replace(",", " ")\n        for fmt in date_formats:\n            try:\n                dt = datetime.strptime(cand, fmt)\n            except Exception:\n                continue\n            year = dt.year + 2000 if dt.year < 100 else dt.year\n            dt = dt.replace(year=year)\n            return dt.strftime("%Y-%m-%d")\n        for fmt in date_formats:\n            try:\n                dt = datetime.strptime(cleaned, fmt)\n            except Exception:\n                continue\n            year = dt.year + 2000 if dt.year < 100 else dt.year\n            dt = dt.replace(year=year)\n            return dt.strftime("%Y-%m-%d")\n    return None\n\n\n'''
    text = text.replace(marker, func + marker)

p.write_text(text)
