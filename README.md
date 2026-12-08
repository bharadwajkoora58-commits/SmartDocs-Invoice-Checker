# SmartDocs: Invoice Verification Application – KOORA BHARADWAJ


## The problem, in my words

Businesses receive invoices in different formats, including PDFs and scanned images. Manually checking every invoice for missing information, duplicate entries, and incorrect calculations can take time and lead to human errors.

I built SmartDocs to simplify the initial invoice verification process by automatically extracting important invoice details and identifying potential issues before human review.

## Questions I asked (and the answers), and questions I'd still ask

**Questions I considered while building the application:**

1. How can invoice details be extracted from both digital PDFs and scanned documents?
   - I used PyMuPDF for text-based PDFs and Tesseract OCR for scanned PDFs and images.

2. How can duplicate invoices be identified?
   - I used vendor name and invoice number to identify potential duplicate invoices.

3. How can incorrect invoice calculations be detected?
   - I implemented validation checks to compare invoice amounts and identify calculation mismatches.

4. What should happen when important invoice information is missing?
   - The application flags the invoice for human review.

**Questions I'd still ask:**

- How should the application handle invoices with different formats and layouts?
- How can extraction accuracy be improved for low-quality scanned documents?
- Should the application support multiple currencies and tax structures?
- How can it integrate with existing accounting systems?

## Assumptions I made

- Invoices may be uploaded as PDFs or image files.
- Important invoice fields include vendor name, invoice number, invoice date, due date, subtotal, CGST, SGST, and grand total.
- Vendor name and invoice number can be used to identify potential duplicate invoices.
- Missing information or calculation mismatches should be flagged for human verification.
- Automated validation should support human decision-making rather than replace it.

## What I built and how to run it

SmartDocs is a Python-based invoice verification application developed using Streamlit.

**Key features:**

- Upload invoices in PDF, PNG, JPG, and JPEG formats.
- Extract invoice details using PyMuPDF.
- Perform OCR on scanned PDFs and images using Tesseract.
- Extract vendor name, invoice number, invoice date, due date, subtotal, CGST, SGST, and grand total.
- Detect duplicate invoices using vendor name and invoice number.
- Identify exact duplicate files using SHA256 hashing.
- Validate invoice calculations.
- Display invoice history.
- Generate three validation statuses:
  - SAFE TO REVIEW
  - NEEDS HUMAN REVIEW
  - DUPLICATE WARNING

**Technologies used:**

- Python
- Streamlit
- PyMuPDF
- Tesseract OCR
- Pytesseract
- Pillow
- Regular Expressions
- SHA256 Hashing

**Installation and setup:**

1. Clone or download the project.
2. Open the project folder in the terminal.
3. Create a virtual environment:

   `python -m venv .venv`

4. Activate the environment:

   Windows PowerShell: `.\.venv\Scripts\Activate.ps1`

5. Install dependencies:

   `pip install streamlit pymupdf pytesseract pillow pandas`

6. Install Tesseract OCR on your system and configure its executable path in `app.py`.

**Run the application:**

`python -m streamlit run app.py`

Open the local URL displayed in the terminal.

## How I checked it works

I tested the application using five scenarios:

| Test scenario | Expected result |
|---|---|
| Normal invoice | SAFE TO REVIEW |
| Duplicate invoice | DUPLICATE WARNING |
| Incorrect grand total | NEEDS HUMAN REVIEW |
| Missing invoice details | NEEDS HUMAN REVIEW |
| Image-based invoice OCR | Successful extraction and validation |

These tests helped verify invoice extraction, duplicate detection, calculation validation, and OCR functionality.

## How I used AI tools

I used AI tools as development assistants during the project.

- To understand Python libraries and their implementation.
- To troubleshoot errors during development.
- To improve invoice data extraction and validation logic.
- To review code structure and fix implementation issues.
- To understand testing scenarios and improve documentation.

I reviewed and tested the generated code while developing the application.

## What I'd do next with more time

- Improve invoice extraction accuracy for different invoice layouts.
- Support more languages and currencies.
- Add user authentication and secure invoice storage.
- Improve the user interface and reporting features.
- Integrate the application with accounting and ERP systems.
- Add more automated test cases for edge conditions.

## Demo

**Demo Video:** [Add your 3–5 minute demo video link here]

## Disclaimer

SmartDocs is an invoice verification support tool. Final invoice approval and payment decisions must always be verified by a human.
