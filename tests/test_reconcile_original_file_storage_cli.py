import sqlite3
import unittest
from unittest.mock import patch

from tools import reconcile_original_file_storage as reconciliation


class ReconciliationTenantInventoryTests(unittest.TestCase):
    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        self.connection.execute("CREATE TABLE firms (id INTEGER PRIMARY KEY, status TEXT NOT NULL)")
        self.connection.executemany(
            "INSERT INTO firms(id, status) VALUES (?, ?)",
            [(1, "active"), (2, "active"), (3, "inactive")],
        )

    def tearDown(self):
        self.connection.close()

    def test_bounded_inventory_returns_ids_within_limit(self):
        with patch.object(reconciliation, "_MAX_RECONCILIATION_TENANTS", 2):
            result = reconciliation._load_bounded_firm_ids(
                self.connection,
                "SELECT id FROM firms WHERE status='active' ORDER BY id",
                inventory_name="Active-firm inventory",
            )

        self.assertEqual(result, {1, 2})

    def test_oversized_inventory_fails_without_returning_partial_ids(self):
        with patch.object(reconciliation, "_MAX_RECONCILIATION_TENANTS", 1):
            with self.assertRaisesRegex(RuntimeError, "exceeds the reconciliation tenant limit"):
                reconciliation._load_bounded_firm_ids(
                    self.connection,
                    "SELECT id FROM firms WHERE status='active' ORDER BY id",
                    inventory_name="Active-firm inventory",
                )

    def test_duplicate_firm_ids_are_rejected_instead_of_collapsed_by_set(self):
        query = "SELECT id FROM firms WHERE id=1 UNION ALL SELECT id FROM firms WHERE id=1"
        with self.assertRaisesRegex(RuntimeError, "duplicate firm ID"):
            reconciliation._load_bounded_firm_ids(
                self.connection,
                query,
                inventory_name="Provisioned-tenant inventory",
            )

    def test_invalid_firm_id_is_rejected(self):
        self.connection.execute("INSERT INTO firms(id, status) VALUES (0, 'active')")
        with patch.object(reconciliation, "_MAX_RECONCILIATION_TENANTS", 3):
            with self.assertRaisesRegex(RuntimeError, "invalid firm ID"):
                reconciliation._load_bounded_firm_ids(
                    self.connection,
                    "SELECT id FROM firms WHERE status='active' ORDER BY id",
                    inventory_name="Active-firm inventory",
                )


if __name__ == "__main__":
    unittest.main()
