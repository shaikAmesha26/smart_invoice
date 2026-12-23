import re
import io
import pdfplumber


def process_invoice(file_bytes, filename):

    text = ""

    if filename.lower().endswith(".pdf"):

        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                text += (page.extract_text() or "") + "\n"

    else:
        raise ValueError(
            "Image OCR is not configured. Please upload a text-based PDF."
        )

    def find(pattern):
        match = re.search(pattern, text, re.IGNORECASE)
        return match.group(1).strip() if match else ""

    vendor = text.splitlines()[0].strip() if text.strip() else ""

    invoice_number = find(
        r"Invoice\s*(?:Number|No\.?)\s*[:#]?\s*([A-Z0-9/-]+)"
    )

    invoice_date = find(
        r"Date\s*[:#]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})"
    )

    subtotal_text = find(
        r"Subtotal\s*[:₹ ]*\s*([\d,]+\.?\d*)"
    )

    tax_text = find(
        r"(?:GST|Tax)\s*(?:Rate)?\s*[: ]*\s*(\d+(?:\.\d+)?)\s*%"
    )

    total_text = find(
        r"Total\s*[:₹ ]*\s*([\d,]+\.?\d*)"
    )

    def amount(value):
        return float(value.replace(",", "")) if value else 0.0

    return {
        "vendor": vendor,
        "invoice_number": invoice_number,
        "invoice_date": invoice_date,
        "subtotal": amount(subtotal_text),
        "tax": amount(tax_text),
        "total": amount(total_text)
    }