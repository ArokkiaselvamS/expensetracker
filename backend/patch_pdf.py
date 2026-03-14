import pathlib, re, textwrap
p = pathlib.Path("extractor.py")
txt = p.read_text()

replacement = textwrap.dedent("""
# ================= PDF TEXT =================


def extract_text_from_pdf(file_bytes: bytes) -> str:

    parts = []
    pages_cache = []

    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                pages_cache.append(page)
                page_text = page.extract_text()
                if page_text:
                    parts.append(page_text)
    except Exception as e:
        print("pdfplumber failed:", e)

    images = []

    try:
        images = convert_from_bytes(file_bytes, dpi=300)
    except Exception as e:
        print("pdf2image failed (likely missing poppler):", e)

    if not images and pages_cache:
        for page in pages_cache:
            try:
                img = page.to_image(resolution=300).original
                images.append(img)
            except Exception as e:
                print("pdfplumber to_image failed:", e)

    for img in images:
        try:
            parts.append(ocr_image(img))
        except Exception as e:
            print("page OCR failed:", e)

    return "\n".join([p for p in parts if p])


# ================= DATE DETECTOR =================
""")

pattern = r"# ================= PDF TEXT =================.*?# ================= DATE DETECTOR ================="
txt = re.sub(pattern, replacement + "# ================= DATE DETECTOR =================", txt, flags=re.S)
p.write_text(txt)
