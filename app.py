import streamlit as st
import pandas as pd

from invoice_processor import process_invoice
from verification import verify_invoice
from database import (
    init_db,
    save_invoice,
    get_invoice_history,
    invoice_exists
)

st.set_page_config(
    page_title="Smart Invoice Verification",
    page_icon="📄",
    layout="centered"
)

init_db()

st.title("📄 Smart Invoice Verification System")
st.write("Upload an invoice to verify its details.")

uploaded_file = st.file_uploader(
    "Upload Invoice",
    type=["pdf", "png", "jpg", "jpeg"]
)

if uploaded_file:

    try:
        details = process_invoice(
            uploaded_file.getvalue(),
            uploaded_file.name
        )

        st.subheader("Invoice Details")

        vendor = st.text_input(
            "Vendor",
            value=details.get("vendor", "")
        )

        number = st.text_input(
            "Invoice Number",
            value=details.get("invoice_number", "")
        )

        date = st.text_input(
            "Invoice Date",
            value=details.get("invoice_date", "")
        )

        subtotal = st.number_input(
            "Subtotal (₹)",
            min_value=0.0,
            value=float(details.get("subtotal", 0) or 0)
        )

        tax = st.number_input(
            "GST Rate (%)",
            min_value=0.0,
            max_value=100.0,
            value=float(details.get("tax", 0) or 0)
        )

        tax_amount = subtotal * tax / 100
        total = subtotal + tax_amount

        st.write(f"GST Amount: ₹{tax_amount:.2f}")
        st.write(f"Total: ₹{total:.2f}")

        invoice = {
            "vendor": vendor,
            "invoice_number": number,
            "invoice_date": date,
            "subtotal": subtotal,
            "tax": tax,
            "total": total
        }

        duplicate = invoice_exists(vendor, number)

        result = verify_invoice(invoice, duplicate)

        st.subheader("Verification Result")

        if result["issues"]:
            st.warning("Invoice needs manual review.")

            for issue in result["issues"]:
                st.write("❌", issue)
        else:
            st.success("No basic verification issues found.")

        if st.button("Save Invoice"):

            try:
                save_invoice(invoice, result)
                st.success("Invoice saved successfully!")
            except Exception as e:
                st.error(f"Save failed: {e}")

    except Exception as e:
        st.error(f"Processing error: {e}")

st.subheader("Invoice History")

history = get_invoice_history()

if history:
    st.dataframe(
        pd.DataFrame(history),
        use_container_width=True
    )
else:
    st.info("No invoices saved yet.")