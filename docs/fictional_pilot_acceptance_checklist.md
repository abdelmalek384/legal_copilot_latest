# Fictional-data pilot checklist

Use this checklist on the exact local checkout. Keep all records fictional; do not upload client files or rely on the app for legal advice.

## Start and sign in
- [ ] Install Python 3.12, create/reuse the local virtual environment, and install `requirements-py312.lock` with `python -m pip install --require-hashes -r requirements-py312.lock`.
- [ ] Before starting the server, run `python scripts/create_local_demo_firm.py` from the repository root. Confirm the default `demo-owner@example.test` identity or supply a unique `.test` address; enter the password only at the hidden prompt.
- [ ] Start using the platform launcher (Mac: `./start_mac.command`; Windows: `start_windows.bat`). The launcher should find the already-created demo owner and avoid first-owner bootstrap.
- [ ] Confirm the printed local URL is loopback-only (`127.0.0.1`) and sign in as the demo owner.
- [ ] Record the app commit SHA and OS/Python version for the test session.

## Core workflows
- [ ] Create and edit a matter; verify saved fields persist after refresh.
- [ ] Add a fictional event, deadline and fee; verify edits and status changes.
- [ ] Generate upload-ready synthetic documents with `python scripts/prepare_fictional_upload_fixtures.py`; select the three DOCX files and `fictional_pdf_sample.pdf` from `runtime-data/fictional-upload-fixtures`.
- [ ] Upload each DOCX and the generated text PDF in the selected matter. Compare extracted text and status against the source fixtures; for the PDF, confirm the `[[PDF_PAGE:1]]` page provenance is retained.
- [ ] Treat the generated PDF as a text-extraction check, not an OCR check. For OCR acceptance, prepare a separate scanned fictional PDF only when local Arabic/English Tesseract dependencies and language data are installed; compare OCR output to the image and treat it as unverified.
- [ ] Download an uploaded original and confirm it matches the uploaded file.
- [ ] Search matter documents and use Document Intelligence signals; confirm signals are labelled as candidates, not established facts.
- [ ] Exercise invoice preview/issue and export using only fictional values.
- [ ] For two-firm isolation, create Firm B before server startup by repeating `python scripts/create_local_demo_firm.py --firm-name "Demo Firm B — Fictional Pilot" --owner-name "Demo Owner B" --owner-email demo-owner-b@example.test`; then verify Firm B cannot access Firm A's matters or documents and vice versa.

## Record defects
For each issue, record: workflow, exact steps, expected result, actual result, severity, OS/browser, and commit SHA. Avoid client data, secrets, session tokens, and real legal deadlines.

## Stop conditions
- Stop immediately if another firm’s data is visible, a file download is not authorized, or a real-data upload is accidentally attempted. Preserve the minimal non-sensitive defect details and do not continue using affected data.
- This checklist is manual acceptance guidance, not a test pass, penetration test, privacy review, or legal validation.
