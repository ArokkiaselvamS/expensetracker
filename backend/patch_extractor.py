import re, textwrap, pathlib
p = pathlib.Path("extractor.py")
txt = p.read_text()
old = 'from PIL import Image, ImageEnhance, ImageFilter\n'
if old in txt:
    txt = txt.replace(old, 'from PIL import Image, ImageEnhance, ImageFilter, ImageOps\n')
preprocess = textwrap.dedent('''
    def preprocess_image(image: Image.Image) -> Image.Image:
        """
        Improve image quality before OCR
        """

        image = image.convert("L")

        # Upscale small images to help OCR
        max_dim = max(image.size)
        if max_dim < 1800:
            scale = min(2.5, 1800 / max_dim)
            new_size = (int(image.width * scale), int(image.height * scale))
            image = image.resize(new_size, Image.LANCZOS)

        image = ImageOps.autocontrast(image)
        image = ImageEnhance.Contrast(image).enhance(2.5)
        image = ImageEnhance.Sharpness(image).enhance(2)

        # Light denoise
        image = image.filter(ImageFilter.MedianFilter())

        # Adaptive-ish threshold
        image = image.point(lambda x: 0 if x < 145 else 255)

        return image


    # ================= OCR =================
''')
txt = re.sub(r"def preprocess_image\(.*?# ================= OCR =================\n", preprocess, txt, flags=re.S)
ocr_new = textwrap.dedent('''
    def ocr_image(image: Image.Image) -> str:

        try:

            image = preprocess_image(image)

            text = pytesseract.image_to_string(
                image,
                lang="eng",
                config="--oem 3 --psm 6"
            )

            if len(text.strip()) < 15:
                # Second pass for sparse / multi-column layouts
                text = pytesseract.image_to_string(
                    image,
                    lang="eng",
                    config="--oem 1 --psm 4"
                )

            print("OCR TEXT:")
            print(text)

            return text

        except Exception as e:

            print("OCR failed:", e)
            return ""


    # ================= PDF TEXT =================
''')
txt = re.sub(r"def ocr_image\(.*?# ================= PDF TEXT =================\n", ocr_new, txt, flags=re.S)
pdf_new = textwrap.dedent('''
    def extract_text_from_pdf(file_bytes: bytes) -> str:

        parts = []

        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        parts.append(page_text)
        except Exception as e:

            print("pdfplumber failed:", e)

        # Always OCR pages so we get scanned PDFs as well
        try:

            images = convert_from_bytes(file_bytes, dpi=300)

            for img in images:
                parts.append(ocr_image(img))

        except Exception as e:

            print("PDF OCR fallback failed:", e)

        return "\n".join([p for p in parts if p])


    # ================= AMOUNT PARSER =================
''')
txt = re.sub(r"def extract_text_from_pdf\(.*?# ================= AMOUNT PARSER =================\n", pdf_new, txt, flags=re.S)
txt = txt.replace('if len(raw_text.strip()) < 10:', 'if len(raw_text.strip()) < 5:')
p.write_text(txt)
