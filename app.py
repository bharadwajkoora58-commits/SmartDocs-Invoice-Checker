import streamlit as st
import pymupdf
import pytesseract
from PIL import Image
from io import BytesIO
import re
import hashlib
import copy

# Tesseract OCR location
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

st.set_page_config(
    page_title="SmartDocs Invoice Checker",
    page_icon="📄",
    layout="centered"
)

st.title("SmartDocs - Invoice Checker")
st.write("Upload an invoice PDF or image to check its details.")

# Store invoice information during the session
if "invoice_records" not in st.session_state:
    st.session_state.invoice_records = {}

if "processed_uploads" not in st.session_state:
    st.session_state.processed_uploads = {}

if "invoice_history" not in st.session_state:
    st.session_state.invoice_history = []

if "active_file_hash" not in st.session_state:
    st.session_state.active_file_hash = None


def find_value(pattern, text):
    match = re.search(pattern, text, re.IGNORECASE)

    if match:
        return match.group(1).strip()

    return "Not found"


def find_amount(label, text):
    pattern = (
        r"(?:" + label + r")\s*:?\s*"
        r"(?:INR|Rs\.?|₹)?\s*"
        r"([\d,]+(?:\.\d{1,2})?)"
    )

    match = re.search(pattern, text, re.IGNORECASE)

    if match:
        try:
            return float(match.group(1).replace(",", ""))
        except ValueError:
            return None

    return None


def extract_vendor(text):
    ignored_words = [
        "tax invoice",
        "invoice",
        "original for recipient",
        "duplicate for transporter",
        "triplicate for supplier"
    ]

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    for line in lines:
        clean_line = re.sub(r"Page\s+\d+.*", "", line, flags=re.IGNORECASE)
        clean_line = clean_line.strip()

        if not clean_line:
            continue

        if any(word in clean_line.lower() for word in ignored_words):
            continue

        if re.search(r"GSTIN|PAN|email|phone|address", clean_line, re.IGNORECASE):
            continue

        return clean_line

    return "Not found"


def extract_invoice_fields(text):
    vendor = extract_vendor(text)

    invoice_number = find_value(
        r"Invoice\s*(?:Number|No\.?|#)\s*:?\s*([A-Z0-9/-]+)",
        text
    )

    invoice_date = find_value(
        r"Invoice\s*Date\s*:?\s*([0-9A-Za-z/-]+)",
        text
    )

    due_date = find_value(
        r"Due\s*Date\s*:?\s*([0-9A-Za-z/-]+)",
        text
    )

    subtotal = find_amount(r"Subtotal", text)
    cgst = find_amount(r"CGST(?:\s*\(\s*\d+(?:\.\d+)?%\s*\))?", text)
    sgst = find_amount(r"SGST(?:\s*\(\s*\d+(?:\.\d+)?%\s*\))?", text)
    grand_total = find_amount(r"Grand\s*Total", text)

    return {
        "Vendor": vendor,
        "Invoice Number": invoice_number,
        "Invoice Date": invoice_date,
        "Due Date": due_date,
        "Subtotal": subtotal,
        "CGST": cgst,
        "SGST": sgst,
        "Grand Total": grand_total
    }


def read_pdf(file_bytes):
    text = ""

    pdf = pymupdf.open(stream=file_bytes, filetype="pdf")

    for page in pdf:
        page_text = page.get_text()
        text += page_text + "\n"

        # Use OCR if the PDF page has no readable text
        if len(page_text.strip()) < 20:
            pix = page.get_pixmap(dpi=200)
            image = Image.open(BytesIO(pix.tobytes("png")))
            text += pytesseract.image_to_string(image) + "\n"

    pdf.close()

    return text


def read_image(file_bytes):
    image = Image.open(BytesIO(file_bytes))
    return pytesseract.image_to_string(image)


def check_invoice(fields):
    vendor = fields["Vendor"]
    invoice_number = fields["Invoice Number"]

    # Check whether the invoice was already uploaded
    invoice_key = (vendor.lower(), invoice_number.lower())

    duplicate = False

    if vendor != "Not found" and invoice_number != "Not found":
        if invoice_key in st.session_state.invoice_records:
            duplicate = True
        else:
            st.session_state.invoice_records[invoice_key] = True

    # Check for missing information
    required_fields = [
        "Vendor",
        "Invoice Number",
        "Invoice Date",
        "Due Date",
        "Subtotal",
        "CGST",
        "SGST",
        "Grand Total"
    ]

    missing_fields = []

    for field in required_fields:
        value = fields[field]

        if value == "Not found" or value is None:
            missing_fields.append(field)

    # Check invoice calculation
    calculation_passed = False

    if not missing_fields:
        expected_total = (
            fields["Subtotal"] +
            fields["CGST"] +
            fields["SGST"]
        )

        actual_total = fields["Grand Total"]

        if abs(expected_total - actual_total) <= 0.02:
            calculation_passed = True

    # Decide final status
    if duplicate:
        status = "DUPLICATE WARNING"

    elif missing_fields or not calculation_passed:
        status = "NEEDS HUMAN REVIEW"

    else:
        status = "SAFE TO REVIEW"

    return {
        "fields": fields,
        "duplicate": duplicate,
        "missing_fields": missing_fields,
        "calculation_passed": calculation_passed,
        "status": status
    }


uploaded_file = st.file_uploader(
    "Upload Invoice",
    type=["pdf", "png", "jpg", "jpeg"]
)

if uploaded_file is not None:

    file_bytes = uploaded_file.getvalue()
    file_hash = hashlib.sha256(file_bytes).hexdigest()

    # Process only when a new file is selected
    if file_hash != st.session_state.active_file_hash:

        try:
            if uploaded_file.name.lower().endswith(".pdf"):
                extracted_text = read_pdf(file_bytes)
            else:
                extracted_text = read_image(file_bytes)

            fields = extract_invoice_fields(extracted_text)

            # Check if this exact file was uploaded earlier
            if file_hash in st.session_state.processed_uploads:
                result = copy.deepcopy(
                    st.session_state.processed_uploads[file_hash]
                )

                result["duplicate"] = True
                result["status"] = "DUPLICATE WARNING"

            else:
                result = check_invoice(fields)

                st.session_state.processed_uploads[file_hash] = (
                    copy.deepcopy(result)
                )

            st.session_state.active_file_hash = file_hash

            st.session_state.invoice_history.append({
                "File Name": uploaded_file.name,
                "Vendor": result["fields"]["Vendor"],
                "Invoice Number": result["fields"]["Invoice Number"],
                "Status": result["status"]
            })

        except Exception as error:
            st.error("Unable to read this invoice.")
            st.write("Error:", error)
            result = None

    else:
        result = st.session_state.processed_uploads.get(file_hash)

    if result is not None:

        st.subheader("Extracted Invoice Details")

        fields = result["fields"]

        for field, value in fields.items():
            if value is None:
                value = "Not found"

            st.write(f"**{field}:** {value}")

        st.divider()

        st.subheader("Validation Results")

        if result["duplicate"]:
            st.warning("This invoice appears to be a duplicate.")

        else:
            st.success("Duplicate check passed.")

        if result["missing_fields"]:
            st.warning("Some invoice details are missing:")
            st.write(", ".join(result["missing_fields"]))

        elif result["calculation_passed"]:
            st.success("Invoice calculation passed.")

        else:
            st.error("Invoice calculation failed.")

            if (
                fields["Subtotal"] is not None
                and fields["CGST"] is not None
                and fields["SGST"] is not None
                and fields["Grand Total"] is not None
            ):
                expected = (
                    fields["Subtotal"] +
                    fields["CGST"] +
                    fields["SGST"]
                )

                st.write(f"Expected Total: ₹{expected:.2f}")
                st.write(
                    f"Invoice Total: ₹{fields['Grand Total']:.2f}"
                )

        st.divider()

        st.subheader("Final Invoice Status")

        if result["status"] == "SAFE TO REVIEW":
            st.success("SAFE TO REVIEW")

        elif result["status"] == "DUPLICATE WARNING":
            st.error("DUPLICATE WARNING")

        else:
            st.warning("NEEDS HUMAN REVIEW")

        st.caption(
            "This system supports invoice checking. "
            "A human must verify the invoice before approving payment."
        )


# Invoice upload history
st.divider()
st.subheader("Invoice History")

if st.session_state.invoice_history:

    st.dataframe(
        st.session_state.invoice_history,
        use_container_width=True
    )

else:
    st.info("No invoices have been checked yet.")


if st.button("Clear Invoice History"):

    st.session_state.invoice_records = {}
    st.session_state.processed_uploads = {}
    st.session_state.invoice_history = []
    st.session_state.active_file_hash = None

    st.rerun()

