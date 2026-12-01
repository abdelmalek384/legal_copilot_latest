"""Authorization and spreadsheet-safe CSV export for the invoice ledger."""
import csv
import io
import unittest

from tests.invoice_test_support import InvoiceTestSupport


class InvoiceCsvExportTests(InvoiceTestSupport, unittest.TestCase):
    def test_export_contains_exact_piaster_totals_and_only_visible_firm_invoices(self):
        draft = self.create_draft().json()
        issued = self.mutate(self.client_a, "post", f"/invoices/{draft['id']}/issue").json()
        payment = {
            "amount_piasters": 5000, "paid_on": "2026-11-03", "method": "instapay",
            "reference": "CSV-REF-001", "note": "", "idempotency_key": "csv-export-key-01",
        }
        self.mutate(self.client_a, "post", f"/invoices/{issued['id']}/payments", json=payment)

        response = self.client_a.get("/invoices/export.csv")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertIn("text/csv", response.headers["content-type"])
        self.assertIn('attachment; filename="legal-copilot-invoices.csv"',
                      response.headers["content-disposition"])
        self.assertTrue(response.content.startswith(b"\xef\xbb\xbf"))
        rows = list(csv.DictReader(io.StringIO(response.content.decode("utf-8-sig"))))
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row["invoice_number"], issued["invoice_number"])
        self.assertEqual(row["payment_state"], "partially_paid")
        self.assertEqual(row["total_egp"], "175.00")
        self.assertEqual(row["paid_egp"], "50.00")
        self.assertEqual(row["balance_egp"], "125.00")
        self.assertEqual(row["currency"], "EGP")

        other_firm = self.client_b.get("/invoices/export.csv")
        self.assertEqual(other_firm.status_code, 200, other_firm.text)
        self.assertEqual(
            list(csv.DictReader(io.StringIO(other_firm.content.decode("utf-8-sig")))),
            [],
        )
        nonmember = self.client_nonmember.get("/invoices/export.csv")
        self.assertEqual(nonmember.status_code, 200, nonmember.text)
        self.assertEqual(
            list(csv.DictReader(io.StringIO(nonmember.content.decode("utf-8-sig")))),
            [],
        )

    def test_csv_imported_formula_cells_are_neutralized_on_invoice_export(self):
        malicious_title = '=HYPERLINK("https://attacker.example","open")'
        malicious_client = '+CMD|/C calc!A0'
        csv_buffer = io.StringIO(newline="")
        writer = csv.writer(csv_buffer, delimiter=";", lineterminator="\n")
        writer.writerow(("title", "client"))
        writer.writerow((malicious_title, malicious_client))
        imported = self.mutate(
            self.client_a,
            "post",
            "/cases/import.csv",
            json={"csv": csv_buffer.getvalue()},
        )
        self.assertEqual(imported.status_code, 200, imported.text)
        self.assertEqual(imported.json()["created"], 1)
        imported_case = next(
            case for case in self.client_a.get("/cases").json()
            if case["title"] == malicious_title
        )
        original_case_id = self.case_id
        try:
            self.case_id = imported_case["id"]
            draft = self.create_draft().json()
            self.mutate(self.client_a, "post", f"/invoices/{draft['id']}/issue")
            response = self.client_a.get("/invoices/export.csv")
            self.assertEqual(response.status_code, 200, response.text)
            rows = list(csv.DictReader(io.StringIO(response.content.decode("utf-8-sig"))))
            imported_row = next(row for row in rows if row["case_title"] == "'" + malicious_title)
            self.assertEqual(imported_row["client_name"], "'" + malicious_client)
        finally:
            self.case_id = original_case_id

    def test_export_filters_match_invoice_list_and_formula_prefixes_are_neutralized(self):
        draft = self.create_draft().json()
        issued = self.mutate(self.client_a, "post", f"/invoices/{draft['id']}/issue").json()
        unpaid = self.client_a.get("/invoices/export.csv?payment_state=unpaid")
        self.assertEqual(unpaid.status_code, 200, unpaid.text)
        rows = list(csv.DictReader(io.StringIO(unpaid.content.decode("utf-8-sig"))))
        self.assertEqual([row["invoice_number"] for row in rows], [issued["invoice_number"]])

        self.assertEqual(app_safe("=HYPERLINK(\"https://bad.example\")"),
                         "'=HYPERLINK(\"https://bad.example\")")
        for value in ("\\t=1+1", "\\r\\n+1+1", "\\ufeff@SUM(1,1)"):
            with self.subTest(value=repr(value)):
                self.assertEqual(app_safe(value), "'" + value)
        self.assertEqual(app_safe("  @SUM(1,1)"), "'  @SUM(1,1)")
        self.assertEqual(app_safe("\u00a0=HYPERLINK(\"https://bad.example\")"),
                         "'\u00a0=HYPERLINK(\"https://bad.example\")")
        self.assertEqual(app_safe("\u2003+CMD|/C calc!A0"),
                         "'\u2003+CMD|/C calc!A0")
        self.assertEqual(app_safe("Client Snapshot"), "Client Snapshot")


def app_safe(value):
    import app
    return app._invoice_csv_text(value)


if __name__ == "__main__":
    unittest.main()
