from pathlib import Path
import re
p=Path("extractor.py")
txt=p.read_text()
pattern='''def parse_amount(s: str) -> Optional[float]:
    clean = re.sub(r"[^0-9.]", "", str(s))
    m = re.search(r"\\d+\\.?\\d*", clean)
    if m:
        return float(m.group())
    return None
'''
import_text='import io\nimport re\nfrom datetime import datetime\nfrom typing import Optional, List, Dict, Any\n'
if 'def parse_amount' in txt:
    txt = re.sub(r'def parse_amount\(.*?return None', pattern, txt, flags=re.S)
p.write_text(txt)
