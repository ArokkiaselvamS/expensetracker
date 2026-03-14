from pathlib import Path
import re
p = Path("extractor.py")
txt = p.read_text()
pattern = r"\n    print\(\"OCR TEXT LENGTH:\", len\(raw_text\)\)\n\n    if len\(raw_text\.strip\(\)\) < 5:\n\n        return \{\n            \"error\": \"Could not read text from this file\. Please use a clearer image with good lighting.\"\n        \}\n\n"
txt = re.sub(pattern, "\n    print(\"OCR TEXT LENGTH:\", len(raw_text))\n\n", txt, flags=re.S)
p.write_text(txt)
