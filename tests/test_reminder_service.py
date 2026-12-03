import sqlite3
import threading
import time
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from database_runtime import DatabaseRuntime
from tools.reminder_email import SMTPConfig
from tools.reminder_outbox import ReminderOutboxError, claim_next, enqueue_plan, finish_attempt, retry_failed
from tools.reminder_schedule import ReminderScheduleError, build_reminder_plan
from tools.reminder_service import (
    _ReadOnlyReminderRuntime, _date_only, main, outbox_status, run_scheduler,
)


class ReminderServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.runtime = DatabaseRuntime(
            self.root / "control.sqlite3", self.root / "tenants", self.root / "corpus.sqlite3"
        )
        self.runtime.initialize()
        self.firm_id, _ = self.runtime.provision_firm("Reminder Firm")
        self.user_id = self.runtime.create_global_identity(
            "Reminder User", "reminder-user@example.test", "test-password-hash"
        )
        self.runtime.create_firm_membership(self.user_id, self.firm_id, "lawyer")
        self.control = self.runtime.control_connection()
        self.tenant = self.runtime._tenant_router.connection_for_firm(self.firm_id)
        self.case_id = self.tenant.execute(
            "INSERT INTO cases(title,firm_id,created_by) VALUES(?,?,?)",
            ("Private matter title", self.firm_id, self.user_id),
        ).lastrowid
        self.tenant.execute(
            "INSERT INTO members(case_id,user_id,role) VALUES(?,?,?)",
            (self.case_id, self.user_id, "lawyer"),
        )
        self.task_id = self.tenant.execute(
            "INSERT INTO tasks(case_id,title,assignee,due,status,created_by) VALUES(?,?,?,?,?,?)",
            (self.case_id, "Private task title", self.user_id, "2026-10-27", "open", self.user_id),
        ).lastrowid
        self.tenant.commit()
        self.now = datetime(2026, 10, 26, 8, 0, tzinfo=timezone.utc)
        self.smtp = SMTPConfig(
            "smtp.example.test", 587, "notices@example.test", "smtp-user", "test-password"
        )

    def tearDown(self):
        self.runtime.close_current_thread()
        self.temp.cleanup()

    def test_date_only_rejects_non_iso_suffixes_but_accepts_iso_datetimes(self):
        for value, expected in (
            ("2026-01-02", "2026-01-02"),
            ("2026-01-02T13:45:00+02:00", "2026-01-02"),
            ("2026-01-02 13:45:00", "2026-01-02"),
            ("2026-01-02garbage", None),
            ("2026-01-02Tnot-a-time", None),
            ("2026-01-02\\nforged", None),
            ("2026-01-02/extra", None),
        ):
            with self.subTest(value=value):
                self.assertEqual(_date_only(value), expected)

    def test_default_dry_run_does_not_write_outbox_or_send(self):
        report = run_scheduler(
            self.runtime, now=self.now, timezone_name="Africa/Cairo", send=False
        )
        self.assertEqual(report["mode"], "dry_run")
        self.assertEqual(report["reminders_planned"], 1)
        self.assertEqual(report["reminders_queued"], 0)
        self.assertEqual(
            self.tenant.execute("SELECT COUNT(*) FROM reminder_deliveries").fetchone()[0], 0
        )

    def test_scheduler_respects_per_user_deadline_and_session_preferences(self):
        self.tenant.execute(
            "INSERT INTO deadlines(case_id,title,due,status,created_by) VALUES(?,?,?,?,?)",
            (self.case_id, "Private deadline", "2026-10-27", "open", self.user_id),
        )
        self.tenant.execute(
            "INSERT INTO sessions(case_id,date,note,done) VALUES(?,?,?,0)",
            (self.case_id, "2026-10-26", "Private hearing",),
        )
        self.tenant.execute(
            "INSERT INTO reminder_preferences(user_id,email_enabled,deadline_7_days,deadline_3_days,"
            "deadline_1_day,deadline_day_of,deadline_overdue,session_day_of,task_reminders) "
            "VALUES(?,1,1,1,0,1,1,0,0)",
            (self.user_id,),
        )
        self.tenant.commit()
        report = run_scheduler(
            self.runtime, now=self.now, timezone_name="Africa/Cairo", send=False
        )
        self.assertEqual(report["reminders_planned"], 0)

    def test_scheduler_rejects_naive_clock_and_unknown_timezone_before_work(self):
        with self.assertRaisesRegex(ReminderScheduleError, "timezone-aware"):
            run_scheduler(
                self.runtime, now=datetime(2026, 10, 26, 8, 0),
                timezone_name="Africa/Cairo", send=False,
            )
        with self.assertRaisesRegex(ReminderScheduleError, "valid IANA timezone"):
            run_scheduler(
                self.runtime, now=self.now, timezone_name="Not/A_Timezone", send=False,
            )
        self.assertEqual(
            self.tenant.execute("SELECT COUNT(*) FROM reminder_deliveries").fetchone()[0],
            0,
        )

    def test_scheduler_rejects_invalid_lead_windows_before_work(self):
        for lead_days in (True, 0, 31, "7", (), (1, True), (0, 3)):
            with self.subTest(lead_days=lead_days):
                with self.assertRaisesRegex(ReminderScheduleError, "lead_days must be"):
                    run_scheduler(
                        self.runtime, now=self.now, timezone_name="Africa/Cairo",
                        lead_days=lead_days, send=False,
                    )
        self.assertEqual(
            self.tenant.execute("SELECT COUNT(*) FROM reminder_deliveries").fetchone()[0],
            0,
        )

    def test_scheduler_rejects_invalid_send_limits_before_database_or_smtp_work(self):
        for limit in (0, -1, 1001, True, 1.5):
            with self.subTest(max_send=limit):
                with patch("tools.reminder_service.send_reminder_email") as sender:
                    with self.assertRaisesRegex(ReminderOutboxError, "max_send must be between 1 and 1000"):
                        run_scheduler(
                            self.runtime, now=self.now, timezone_name="Africa/Cairo",
                            send=True, smtp_config=self.smtp,
                            app_url="https://app.example.test", max_send=limit,
                        )
                sender.assert_not_called()
                self.assertEqual(
                    self.tenant.execute("SELECT COUNT(*) FROM reminder_deliveries").fetchone()[0],
                    0,
                )

    def test_send_fails_closed_when_stored_reminder_preferences_are_invalid(self):
        self.tenant.execute("PRAGMA ignore_check_constraints=ON")
        self.tenant.execute(
            "INSERT INTO reminder_preferences(user_id,email_enabled) VALUES(?,2)",
            (self.user_id,),
        )
        self.tenant.commit()
        with patch("tools.reminder_service.send_reminder_email") as sender:
            with self.assertRaisesRegex(ReminderOutboxError, "preferences contain invalid values"):
                run_scheduler(
                    self.runtime, now=self.now, timezone_name="Africa/Cairo", send=True,
                    smtp_config=self.smtp, app_url="https://app.example.test", max_send=10,
                )
        sender.assert_not_called()
        self.assertEqual(
            self.tenant.execute("SELECT COUNT(*) FROM reminder_deliveries").fetchone()[0],
            0,
        )

    def test_send_fails_closed_when_reminder_preferences_schema_is_missing(self):
        self.tenant.execute("DROP TABLE reminder_preferences")
        self.tenant.commit()
        with patch("tools.reminder_service.send_reminder_email") as sender:
            with self.assertRaises(sqlite3.OperationalError):
                run_scheduler(
                    self.runtime, now=self.now, timezone_name="Africa/Cairo", send=True,
                    smtp_config=self.smtp, app_url="https://app.example.test", max_send=10,
                )
        self.assertEqual(sender.call_count, 0)
        self.assertEqual(
            self.tenant.execute("SELECT COUNT(*) FROM reminder_deliveries").fetchone()[0],
            0,
        )

    def test_scheduler_plans_court_sessions_on_the_day_only(self):
        self.tenant.execute(
            "INSERT INTO sessions(case_id,date,note,done) VALUES(?,?,?,0)",
            (self.case_id, "2026-10-26", "Private hearing",),
        )
        self.tenant.execute(
            "INSERT INTO sessions(case_id,date,note,done) VALUES(?,?,?,0)",
            (self.case_id, "2026-10-27", "Next-day hearing",),
        )
        self.tenant.execute(
            "INSERT INTO reminder_preferences(user_id,email_enabled,deadline_7_days,deadline_3_days,"
            "deadline_1_day,deadline_day_of,deadline_overdue,session_day_of,task_reminders) "
            "VALUES(?,1,1,1,1,1,1,1,0)",
            (self.user_id,),
        )
        self.tenant.commit()
        report = run_scheduler(
            self.runtime, now=self.now, timezone_name="Africa/Cairo", send=False
        )
        self.assertEqual(report["reminders_planned"], 1)

    def test_read_only_dry_run_uses_query_only_connections(self):
        readonly = _ReadOnlyReminderRuntime(self.runtime)
        try:
            report = run_scheduler(
                readonly, now=self.now, timezone_name="Africa/Cairo", send=False
            )
            self.assertEqual(report["reminders_planned"], 1)
            control = readonly.control_connection()
            tenant = readonly._tenant_router.connection_for_firm(self.firm_id)
            self.assertEqual(control.execute("PRAGMA query_only").fetchone()[0], 1)
            self.assertEqual(tenant.execute("PRAGMA query_only").fetchone()[0], 1)
            with self.assertRaises(sqlite3.OperationalError):
                tenant.execute("UPDATE tasks SET status='done' WHERE id=?", (self.task_id,))
        finally:
            readonly.close_current_thread()

    def test_cli_dry_run_does_not_call_database_runtime_initialize(self):
        from contextlib import redirect_stdout
        import io

        with patch("tools.reminder_service.DatabaseRuntime.from_env", return_value=self.runtime), \
             patch.object(DatabaseRuntime, "initialize", side_effect=AssertionError("initialize must not run")), \
             redirect_stdout(io.StringIO()):
            self.assertEqual(main([]), 0)

    def test_cli_status_does_not_call_database_runtime_initialize(self):
        from contextlib import redirect_stdout
        import io

        with patch("tools.reminder_service.DatabaseRuntime.from_env", return_value=self.runtime), \
             patch.object(DatabaseRuntime, "initialize", side_effect=AssertionError("initialize must not run")), \
             redirect_stdout(io.StringIO()):
            self.assertEqual(main(["--status"]), 0)

    def test_status_report_is_read_only_and_contains_only_counts(self):
        plan = build_reminder_plan(
            [{"kind": "task", "event_id": str(self.task_id), "due_date": "2026-10-27", "is_complete": False}],
            str(self.user_id), self.now, "Africa/Cairo", str(self.firm_id),
        )
        enqueue_plan(self.tenant, plan, firm_id=self.firm_id, recipient_user_id=self.user_id)
        before = self.tenant.execute("SELECT status,COUNT(*) FROM reminder_deliveries GROUP BY status").fetchall()
        report = outbox_status(self.runtime)
        after = self.tenant.execute("SELECT status,COUNT(*) FROM reminder_deliveries GROUP BY status").fetchall()
        self.assertEqual(report["mode"], "status")
        self.assertEqual(report["totals"]["queued"], 1)
        self.assertEqual(before, after)
        self.assertNotIn("reminder-user@example.test", str(report))
        self.assertNotIn("Private matter title", str(report))

    def test_send_mode_queues_atomically_rechecks_authorization_and_records_acceptance(self):
        with patch(
            "tools.reminder_service.send_reminder_email",
            return_value={"status": "accepted_by_smtp", "attempts": 1, "error_code": None},
        ) as sender:
            report = run_scheduler(
                self.runtime, now=self.now, timezone_name="Africa/Cairo", send=True,
                smtp_config=self.smtp, app_url="https://app.example.test", max_send=10,
            )
        self.assertEqual(report["reminders_queued"], 1)
        self.assertEqual(report["smtp_accepted"], 1)
        self.assertEqual(report["failed"], 0)
        self.assertEqual(sender.call_count, 1)
        payload = sender.call_args.args[0]
        self.assertEqual(payload["event_type"], "task")
        self.assertNotIn("Private matter title", str(payload))
        row = self.tenant.execute("SELECT * FROM reminder_deliveries").fetchone()
        self.assertEqual(row["status"], "accepted_by_smtp")
        self.assertEqual(row["attempt_count"], 1)

    def test_delivery_leases_use_wall_clock_not_planning_override(self):
        with patch(
            "tools.reminder_service.send_reminder_email",
            return_value={"status": "accepted_by_smtp", "attempts": 1, "error_code": None},
        ), patch("tools.reminder_service.claim_next", wraps=claim_next) as claim, patch(
            "tools.reminder_service.finish_attempt", wraps=finish_attempt
        ) as finish:
            report = run_scheduler(
                self.runtime, now=self.now, timezone_name="Africa/Cairo", send=True,
                smtp_config=self.smtp, app_url="https://app.example.test", max_send=10,
            )

        self.assertEqual(report["smtp_accepted"], 1)
        claim_time = claim.call_args_list[0].kwargs["now"]
        finish_time = finish.call_args_list[0].kwargs["now"]
        self.assertGreater(claim_time, self.now)
        self.assertGreaterEqual(finish_time, claim_time)
        self.assertNotEqual(claim_time, self.now)
        self.assertNotEqual(finish_time, self.now)

    def test_post_submission_ambiguity_is_quarantined_and_not_retryable(self):
        with patch(
            "tools.reminder_service.send_reminder_email",
            return_value={
                "status": "ambiguous", "attempts": 1,
                "error_code": "smtp_submission_ambiguous",
            },
        ) as sender:
            report = run_scheduler(
                self.runtime, now=self.now, timezone_name="Africa/Cairo", send=True,
                smtp_config=self.smtp, app_url="https://app.example.test", max_send=10,
            )

        self.assertEqual(sender.call_count, 1)
        self.assertEqual(report["ambiguous"], 1)
        self.assertEqual(report["failed"], 0)
        row = self.tenant.execute("SELECT * FROM reminder_deliveries").fetchone()
        self.assertEqual(row["status"], "ambiguous")
        self.assertEqual(row["last_error_code"], "smtp_submission_ambiguous")
        attempt = self.tenant.execute("SELECT * FROM reminder_delivery_attempts").fetchone()
        self.assertEqual(attempt["status"], "ambiguous")
        self.assertEqual(attempt["error_code"], "smtp_submission_ambiguous")
        self.assertFalse(retry_failed(self.tenant, row["idempotency_key"], now=self.now))

    def test_nonmember_assignee_is_not_queued(self):
        other_id = self.runtime.create_global_identity(
            "Not a Case Member", "not-case-member@example.test", "test-password-hash"
        )
        self.runtime.create_firm_membership(other_id, self.firm_id, "lawyer")
        self.tenant.execute("UPDATE tasks SET assignee=? WHERE id=?", (other_id, self.task_id))
        self.tenant.commit()
        report = run_scheduler(
            self.runtime, now=self.now, timezone_name="Africa/Cairo", send=False
        )
        self.assertEqual(report["reminders_planned"], 0)
        self.assertEqual(
            self.tenant.execute("SELECT COUNT(*) FROM reminder_deliveries").fetchone()[0], 0
        )

    def test_queued_reminder_is_not_sent_after_firm_membership_revocation(self):
        plan = build_reminder_plan(
            [{"kind": "task", "event_id": str(self.task_id), "due_date": "2026-10-27", "is_complete": False}],
            str(self.user_id), self.now, "Africa/Cairo", str(self.firm_id),
        )
        enqueue_plan(self.tenant, plan, firm_id=self.firm_id, recipient_user_id=self.user_id)
        self.control.execute(
            "UPDATE firm_memberships SET status='revoked' WHERE user_id=? AND firm_id=?",
            (self.user_id, self.firm_id),
        )
        self.control.commit()
        with patch("tools.reminder_service.send_reminder_email") as sender:
            report = run_scheduler(
                self.runtime, now=self.now, timezone_name="Africa/Cairo", send=True,
                smtp_config=self.smtp, app_url="https://app.example.test",
            )
        self.assertEqual(sender.call_count, 0)
        self.assertEqual(report["skipped_unauthorized_or_stale"], 1)
        row = self.tenant.execute("SELECT status,last_error_code FROM reminder_deliveries").fetchone()
        self.assertEqual(row["status"], "failed")
        self.assertEqual(row["last_error_code"], "recipient_not_active")
        attempt = self.tenant.execute("SELECT * FROM reminder_delivery_attempts").fetchone()
        self.assertEqual(attempt["status"], "failed")
        self.assertEqual(attempt["smtp_attempts"], 0)
        self.assertEqual(attempt["error_code"], "recipient_not_active")

    def test_queued_reminder_is_not_sent_after_user_account_is_disabled(self):
        plan = build_reminder_plan(
            [{"kind": "task", "event_id": str(self.task_id), "due_date": "2026-10-27", "is_complete": False}],
            str(self.user_id), self.now, "Africa/Cairo", str(self.firm_id),
        )
        enqueue_plan(self.tenant, plan, firm_id=self.firm_id, recipient_user_id=self.user_id)
        self.control.execute("UPDATE users SET status='disabled' WHERE id=?", (self.user_id,))
        self.control.commit()
        with patch("tools.reminder_service.send_reminder_email") as sender:
            report = run_scheduler(
                self.runtime, now=self.now, timezone_name="Africa/Cairo", send=True,
                smtp_config=self.smtp, app_url="https://app.example.test",
            )
        self.assertEqual(sender.call_count, 0)
        self.assertEqual(report["skipped_unauthorized_or_stale"], 1)
        row = self.tenant.execute("SELECT status,last_error_code FROM reminder_deliveries").fetchone()
        self.assertEqual(row["status"], "failed")
        self.assertEqual(row["last_error_code"], "recipient_not_active")

    def test_queued_reminder_is_not_sent_after_firm_is_disabled(self):
        plan = build_reminder_plan(
            [{"kind": "task", "event_id": str(self.task_id), "due_date": "2026-10-27", "is_complete": False}],
            str(self.user_id), self.now, "Africa/Cairo", str(self.firm_id),
        )
        enqueue_plan(self.tenant, plan, firm_id=self.firm_id, recipient_user_id=self.user_id)
        self.control.execute("UPDATE firms SET status='disabled' WHERE id=?", (self.firm_id,))
        self.control.commit()
        with patch("tools.reminder_service.send_reminder_email") as sender:
            report = run_scheduler(
                self.runtime, now=self.now, timezone_name="Africa/Cairo", send=True,
                smtp_config=self.smtp, app_url="https://app.example.test",
            )
        self.assertEqual(sender.call_count, 0)
        # Disabled firms are not processed by the scheduler at all.
        self.assertEqual(report["firms_scanned"], 0)
        row = self.tenant.execute("SELECT status FROM reminder_deliveries").fetchone()
        self.assertEqual(row["status"], "queued")

    def test_queued_reminder_is_not_sent_after_case_membership_revocation(self):
        plan = build_reminder_plan(
            [{"kind": "task", "event_id": str(self.task_id), "due_date": "2026-10-27", "is_complete": False}],
            str(self.user_id), self.now, "Africa/Cairo", str(self.firm_id),
        )
        enqueue_plan(self.tenant, plan, firm_id=self.firm_id, recipient_user_id=self.user_id)
        self.tenant.execute(
            "DELETE FROM members WHERE case_id=? AND user_id=?",
            (self.case_id, self.user_id),
        )
        self.tenant.commit()
        with patch("tools.reminder_service.send_reminder_email") as sender:
            report = run_scheduler(
                self.runtime, now=self.now, timezone_name="Africa/Cairo", send=True,
                smtp_config=self.smtp, app_url="https://app.example.test",
            )
        self.assertEqual(sender.call_count, 0)
        self.assertEqual(report["skipped_unauthorized_or_stale"], 1)
        row = self.tenant.execute("SELECT status,last_error_code FROM reminder_deliveries").fetchone()
        self.assertEqual(row["status"], "failed")
        self.assertEqual(row["last_error_code"], "recipient_not_authorized")
        attempt = self.tenant.execute("SELECT * FROM reminder_delivery_attempts").fetchone()
        self.assertEqual(attempt["status"], "failed")
        self.assertEqual(attempt["smtp_attempts"], 0)
        self.assertEqual(attempt["error_code"], "recipient_not_authorized")

    def test_queued_reminder_is_not_sent_after_event_is_completed(self):
        plan = build_reminder_plan(
            [{"kind": "task", "event_id": str(self.task_id), "due_date": "2026-10-27", "is_complete": False}],
            str(self.user_id), self.now, "Africa/Cairo", str(self.firm_id),
        )
        enqueue_plan(self.tenant, plan, firm_id=self.firm_id, recipient_user_id=self.user_id)
        self.tenant.execute("UPDATE tasks SET status='done' WHERE id=?", (self.task_id,))
        self.tenant.commit()
        with patch("tools.reminder_service.send_reminder_email") as sender:
            report = run_scheduler(
                self.runtime, now=self.now, timezone_name="Africa/Cairo", send=True,
                smtp_config=self.smtp, app_url="https://app.example.test",
            )
        self.assertEqual(sender.call_count, 0)
        self.assertEqual(report["skipped_unauthorized_or_stale"], 1)
        row = self.tenant.execute("SELECT status,last_error_code FROM reminder_deliveries").fetchone()
        self.assertEqual(row["status"], "failed")
        self.assertEqual(row["last_error_code"], "event_no_longer_eligible")
        attempt = self.tenant.execute("SELECT * FROM reminder_delivery_attempts").fetchone()
        self.assertEqual(attempt["status"], "failed")
        self.assertEqual(attempt["smtp_attempts"], 0)
        self.assertEqual(attempt["error_code"], "event_no_longer_eligible")



    def test_scheduler_keeps_two_firms_outboxes_and_recipients_separate(self):
        second_firm_id, _ = self.runtime.provision_firm("Second Reminder Firm")
        second_user_id = self.runtime.create_global_identity(
            "Second Reminder User", "second-reminder@example.test", "test-password-hash"
        )
        self.runtime.create_firm_membership(second_user_id, second_firm_id, "lawyer")
        second_tenant = self.runtime._tenant_router.connection_for_firm(second_firm_id)
        second_case_id = second_tenant.execute(
            "INSERT INTO cases(title,firm_id,created_by) VALUES(?,?,?)",
            ("Second firm private matter", second_firm_id, second_user_id),
        ).lastrowid
        second_tenant.execute(
            "INSERT INTO members(case_id,user_id,role) VALUES(?,?,?)",
            (second_case_id, second_user_id, "lawyer"),
        )
        second_tenant.execute(
            "INSERT INTO tasks(case_id,title,assignee,due,status,created_by) VALUES(?,?,?,?,?,?)",
            (second_case_id, "Second firm private task", second_user_id, "2026-10-27", "open", second_user_id),
        )
        second_tenant.commit()

        with patch(
            "tools.reminder_service.send_reminder_email",
            return_value={"status": "accepted_by_smtp", "attempts": 1, "error_code": None},
        ) as sender:
            report = run_scheduler(
                self.runtime, now=self.now, timezone_name="Africa/Cairo", send=True,
                smtp_config=self.smtp, app_url="https://app.example.test", max_send=10,
            )

        self.assertEqual(report["firms_scanned"], 2)
        self.assertEqual(report["smtp_accepted"], 2)
        recipients = {call.args[1] for call in sender.call_args_list}
        self.assertEqual(recipients, {"reminder-user@example.test", "second-reminder@example.test"})
        first_rows = self.tenant.execute(
            "SELECT recipient_user_id,COUNT(*) AS total FROM reminder_deliveries GROUP BY recipient_user_id"
        ).fetchall()
        second_rows = second_tenant.execute(
            "SELECT recipient_user_id,COUNT(*) AS total FROM reminder_deliveries GROUP BY recipient_user_id"
        ).fetchall()
        self.assertEqual([(row["recipient_user_id"], row["total"]) for row in first_rows], [(self.user_id, 1)])
        self.assertEqual([(row["recipient_user_id"], row["total"]) for row in second_rows], [(second_user_id, 1)])
        payloads = [call.args[0] for call in sender.call_args_list]
        self.assertTrue(all("Private matter title" not in str(payload) for payload in payloads))
        self.assertTrue(all("Second firm private matter" not in str(payload) for payload in payloads))

    def test_concurrent_scheduler_runs_claim_and_send_each_delivery_once(self):
        start = threading.Barrier(2)

        def worker():
            start.wait(timeout=5)
            try:
                return run_scheduler(
                    self.runtime, now=self.now, timezone_name="Africa/Cairo", send=True,
                    smtp_config=self.smtp, app_url="https://app.example.test", max_send=10,
                )
            finally:
                self.runtime.close_current_thread()

        def send_once(*args, **kwargs):
            time.sleep(0.05)
            return {"status": "accepted_by_smtp", "attempts": 1, "error_code": None}

        with patch("tools.reminder_service.send_reminder_email", side_effect=send_once) as sender:
            with ThreadPoolExecutor(max_workers=2) as pool:
                reports = [future.result(timeout=15) for future in [
                    pool.submit(worker), pool.submit(worker),
                ]]

        self.assertEqual(sender.call_count, 1)
        self.assertEqual(sum(report["smtp_accepted"] for report in reports), 1)
        self.assertEqual(sum(report["reminders_queued"] for report in reports), 1)
        rows = self.tenant.execute("SELECT status,attempt_count FROM reminder_deliveries").fetchall()
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]["status"], rows[0]["attempt_count"]), ("accepted_by_smtp", 1))


if __name__ == "__main__":
    unittest.main()
