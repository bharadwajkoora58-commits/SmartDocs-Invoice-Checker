# SmartDocs – Invoice Checker
## Test Report

### Testing Summary
The application was tested using five different invoice scenarios to verify extraction, duplicate detection, OCR, and calculation validation.

| Test Case | Scenario | Expected Result | Actual Result |
|---|---|---|---|
| TC-01 | Normal PDF invoice | SAFE TO REVIEW | PASS |
| TC-02 | Duplicate invoice | DUPLICATE WARNING | PASS |
| TC-03 | Incorrect grand total | NEEDS HUMAN REVIEW | PASS |
| TC-04 | Missing invoice details | NEEDS HUMAN REVIEW | PASS |
| TC-05 | Image-based invoice using OCR | Extract details and validate invoice | PASS |

### Detailed Results

**TC-01 – Normal Invoice**
- Verified vendor, invoice number, dates, subtotal, CGST, SGST, and grand total.
- Calculation matched.
- Result: SAFE TO REVIEW.

**TC-02 – Duplicate Invoice**
- Uploaded an invoice with an already-recorded vendor and invoice number.
- Duplicate was detected.
- Result: DUPLICATE WARNING.

**TC-03 – Incorrect Grand Total**
- Uploaded an invoice where the grand total did not match the subtotal and taxes.
- Calculation mismatch was detected.
- Result: NEEDS HUMAN REVIEW.

**TC-04 – Missing Invoice Details**
- Uploaded an invoice with missing tax and total information.
- Missing fields were identified.
- Result: NEEDS HUMAN REVIEW.

**TC-05 – Image OCR**
- Uploaded a clean invoice image.
- OCR extracted invoice details.
- Calculation validation and duplicate detection were verified.
- Result: PASS.

### Conclusion
All five test scenarios were successfully tested. The application performed the expected invoice extraction and validation checks.

**Note:** SAFE TO REVIEW is not final payment approval. Human verification is required before payment.
