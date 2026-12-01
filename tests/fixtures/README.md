# Fictional pilot fixtures

These files are wholly fictional and carry no legal force. They are intended for manual owner-run testing only. Never treat them as Egyptian law, citations, verified corpus entries, or client documents.

Use the text files directly where accepted, or convert to PDF/DOCX locally for upload. Keep test firm/database data isolated from production.


## Local pilot flow

1. From the repository root, run `python scripts/fictional_demo_check.py` to check that the fictional files are present and labelled as fictional.
2. On macOS, launch `./start_mac.command`. The launcher repeats the fixture check before initializing the local databases and starting the loopback-only server.
3. Create the fictional demo firm with `python scripts/create_local_demo_firm.py` before launching the app, then sign in as its `.test` owner and create a fictional matter.
4. Generate uploadable samples with `python scripts/prepare_fictional_upload_fixtures.py`; upload the three DOCX files and `fictional_pdf_sample.pdf` from `runtime-data/fictional-upload-fixtures`. The PDF exercises text extraction and page provenance, not OCR. Use extracted-text search and inspect the returned excerpt and document provenance.
5. Do not use real client data during this pilot. This fixture check is not a test of extraction quality, tenant isolation, or legal correctness.
