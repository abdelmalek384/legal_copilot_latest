# Fictional pilot fixtures

These files are wholly fictional and carry no legal force. They are intended for manual owner-run testing only. Never treat them as Egyptian law, citations, verified corpus entries, or client documents.

Use the checked-in text files as source fixtures. For actual upload acceptance, run `python scripts/prepare_fictional_upload_fixtures.py` to create three DOCX files and one text-based PDF under the ignored runtime-data directory. Keep test firm/database data isolated from production.


## Local pilot flow

1. From the repository root, run `python scripts/fictional_demo_check.py` to check that the fictional files are present and labelled as fictional.
2. Create the fictional demo firm with `python scripts/create_local_demo_firm.py`; enter the owner password only at the hidden prompt.
3. Launch `./start_mac.command` on macOS or `start_windows.bat` on Windows. Both launchers repeat the fixture check before initializing the local databases and starting the loopback-only server. Sign in as the `.test` owner and create a fictional matter.
4. Generate uploadable samples with `python scripts/prepare_fictional_upload_fixtures.py`; upload the three DOCX files and `fictional_pdf_sample.pdf` from `runtime-data/fictional-upload-fixtures`. The PDF exercises text extraction and page provenance, not OCR. Use extracted-text search and inspect the returned excerpt and document provenance.
5. Do not use real client data during this pilot. This fixture check is not a test of extraction quality, tenant isolation, or legal correctness.
