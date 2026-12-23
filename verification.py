def verify_invoice(invoice, duplicate=False):

    issues = []

    vendor = str(invoice.get("vendor", "")).strip()
    number = str(invoice.get("invoice_number", "")).strip()
    date = str(invoice.get("invoice_date", "")).strip()

    subtotal = float(invoice.get("subtotal", 0) or 0)
    tax = float(invoice.get("tax", 0) or 0)
    total = float(invoice.get("total", 0) or 0)

    if not vendor:
        issues.append("Vendor name is missing")

    if not number:
        issues.append("Invoice number is missing")

    if not date:
        issues.append("Invoice date is missing")

    if subtotal < 0:
        issues.append("Invalid subtotal")

    if not 0 <= tax <= 100:
        issues.append("Invalid GST percentage")

    if total < 0:
        issues.append("Invalid total")

    if duplicate:
        issues.append("Duplicate invoice found")

    if subtotal >= 0 and 0 <= tax <= 100:
        expected_tax = subtotal * tax / 100
        expected_total = subtotal + expected_tax

        if abs(total - expected_total) > 0.01:
            issues.append("Total calculation mismatch")

    return {
        "status": "Needs Review" if issues else "Verified",
        "issues": issues
    }