"""Tenant-local permission ceilings for the standalone edition."""
import json
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field

# Audited endpoint names. Compound actions require every permission.
ROUTES = {}
for line in """account = my_access mfa_confirm mfa_disable mfa_enroll mfa_reenroll mfa_rotate_recovery_codes mfa_verify change_password logout current_session switch_firm accept_invitation_existing_identity get_reminder_preferences put_reminder_preferences
admin = desktop_maintenance set_admin_limits read_access preview_access write_access access_catalog access_history list_firm_answer_corrections review_answer_correction list_firm_product_feedback review_product_feedback get_research_config put_research_config test_research_config get_firm_security_policy put_firm_security_policy case_deletion_audit security_events export_security_events_csv get_firm_billing submit_subscription_payment start_firm_subscription_trial export_firm_data_zip get_firm_profile update_firm_profile list_firm_invitations create_firm_invitation revoke_firm_invitation law_import legal_review_catalog legal_review_coverage legal_review_queue legal_review_events create_legal_review_event add_existing_user_membership list_platform_payment_submissions approve_subscription_payment reject_subscription_payment platform_pilot_metrics export_platform_pilot_metrics setup_first_run setup_health send_setup_test_reminder users create_user disable_user enable_user update_firm_member_role list_firm_answer_ratings export_firm_answer_ratings_csv add_member remove_member put_deadline_holidays
cases.view = cases search_cases case list_litigation_stages list_case_communications
cases.create clients.view = new_case
admin = import_cases_csv
cases.edit = patch_case create_case_communication create_litigation_stage new_note
cases.delete = rm_case
clients.view = list_clients search_clients get_client
admin = create_client import_clients_csv
clients.edit = update_client
schedule.view = deadline_estimate list_schedule_meetings list_schedule_contacts list_case_sessions case_session_history get_deadline_holidays deadline_rules get_schedule_preferences list_schedule_views
schedule.create = new_deadline create_schedule_meeting create_schedule_contact new_session
schedule.edit = patch_schedule_meeting patch_case_session adjourn_case_session deadline_done put_schedule_preferences save_schedule_view update_schedule_view
schedule.delete = delete_schedule_meeting delete_schedule_contact delete_schedule_view
schedule.view tasks.view = dashboard unified_schedule
schedule.view tasks.view export = export_calendar export_schedule_csv
schedule.view export = printable_hearing_sheet
schedule.view tasks.view documents.view = get_schedule_preparation
schedule.edit tasks.view documents.view = put_schedule_preparation
tasks.create = new_task
tasks.assign = claim_task
tasks.edit = finish edit_task
finance.view = invoice_finance_overview finance_overview list_invoices get_invoice
finance.create = new_fee create_invoice
finance.edit = update_invoice issue_invoice record_invoice_payment
finance.delete = void_invoice
finance.view export = print_invoice_payment_receipt print_invoice export_invoice_ledger_csv
documents.view = list_document_chunks get_document_classification list_document_reviews matter_document_entity_mentions matter_document_timeline compare_accessible_document_versions search_library read_library_document search_accessible_documents search_accessible_document_text
documents.create documents.view documents.edit = derive_library_document
documents.create = doc upload create_library_document import_library_text upload_library_original
documents.edit = review_document_chunk save_document_classification
documents.preview = preview_original_document preview_library_original
documents.download = download_original_document download_library_original
documents.delete = list_original_document_deletion_requests request_original_document_deletion approve_original_document_deletion
documents.edit admin = set_original_document_legal_hold list_original_document_legal_hold_events release_original_document_legal_hold original_transfer_history transfer_original library_history move_library_document
research.view documents.view = library_passages research_corpus_availability do_search get_my_answer_rating list_research_conversations get_research_conversation discover_research_metadata reuse_approved_knowledge review_queue list_my_answer_corrections
research.create documents.view = create_research_conversation submit_review
research.edit documents.view = rename_research_conversation knowledge_feedback save_answer_rating suggest_answer_correction
research.delete documents.view = delete_research_conversation
research.approve documents.view = propose_approved_knowledge revoke_approved_knowledge decide_review
research.ai documents.view = do_ask send_research_message
research.ai documents.view schedule.view tasks.view finance.view = case_brief
research.view documents.view cases.edit = save_research_to_matter
documents.view schedule.view = case_draft_skeleton
account = submit_product_feedback list_my_product_feedback
admin = conflict_check""".splitlines():
    requirements, handlers = line.split(" = ")
    for name in handlers.split():
        ROUTES[name] = frozenset(requirements.split())

ACTIONS = set().union(*ROUTES.values()) - {"account", "admin"}
ACTIONS -= {"documents.delete"}  # Original disposal remains an administrator workflow.


class AccessChange(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    expected_version: int = Field(ge=0)
    scope: Literal["all", "assigned", "selected"] = "selected"
    actions: list[str] = Field(default_factory=list, max_length=100)
    case_ids: list[int] = Field(default_factory=list, max_length=500)
    client_ids: list[int] = Field(default_factory=list, max_length=500)
    include_future: bool = False
    confirm_broad: bool = False


class AdminLimits(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    expected_version: int = Field(ge=0)
    administration: bool
    confidential: bool
    confirm_broad: bool = False


def limits(c, uid):
    row = c.execute("SELECT version,administration,confidential FROM admin_limits WHERE user_id=?",
                    (uid,)).fetchone()
    return (row[0], bool(row[1]), bool(row[2])) if row else (0, True, True)


def enforce_admin(c, u, name):
    version, administration, confidential = limits(c, u["id"])
    u["_admin_version"] = version
    u["_confidential"] = confidential
    if not administration and "admin" in ROUTES.get(name, {"admin"}):
        raise HTTPException(403, "Administration restricted")
    if not confidential and name in {"desktop_maintenance", "export_firm_data_zip", "library_history", "update_firm_member_role", "set_admin_limits"}:
        raise HTTPException(403, "Confidential access restricted")


def validate(change, role):
    actions = set(change.actions)
    if actions - ACTIONS or len(actions) != len(change.actions):
        raise HTTPException(422, "Unknown, duplicate or reserved action")
    if role == "junior" and "research.approve" in actions:
        raise HTTPException(422, "Reviewer role required")
    for action in actions:
        if "." in action and action.split(".")[0] + ".view" not in actions:
            raise HTTPException(422, "Grant module view before other actions")
    if actions and "cases.view" not in actions:
        raise HTTPException(422, "Case visibility required")
    if change.scope != "selected" and (change.case_ids or change.client_ids):
        raise HTTPException(422, "Selections require selected scope")
    if change.include_future and not change.client_ids:
        raise HTTPException(422, "Future matters require explicit clients")
    if (change.scope != "selected" or change.include_future) and not change.confirm_broad:
        raise HTTPException(422, "Confirm broad access")
    for ids in (change.case_ids, change.client_ids):
        if len(set(ids)) != len(ids) or any(i <= 0 or i > 2**63-1 for i in ids):
            raise HTTPException(422, "Invalid or duplicate selection")


def policy(c, uid, required):
    row = c.execute("SELECT version,scope,actions FROM access_policies WHERE user_id=?", (uid,)).fetchone()
    if row:
        return row[0], row[1], frozenset(json.loads(row[2]))
    return (0, "selected", frozenset()) if required else (0, "inherited", None)


def permits(u, action):
    return u.get("_actions") is None or action in u["_actions"]


def enforce(c, u, name):
    if u["role"] == "admin":
        return
    required = ROUTES.get(name)
    if required == {"account"}:
        return
    version, scope, actions = policy(c, u["id"], u["requires_access_policy"])
    u["_access_version"] = version
    if actions is None:
        return
    if not required or not required <= actions:
        raise HTTPException(403, "Action unavailable")
    if scope == "selected" and name == "new_case":
        raise HTTPException(403, "New cases require an assigned scope")
    u["_actions"] = actions


def recheck(c, actor):
    if "_admin_version" in actor and limits(c, actor["id"])[0] != actor["_admin_version"]:
        raise HTTPException(409, "Administrator permissions changed")
    if "_access_version" in actor:
        current = policy(c, actor["id"], actor["requires_access_policy"])
        if current[0] != actor["_access_version"]:
            raise HTTPException(409, "Access changed, reload")


def describe(c, uid, firm):
    target = c.execute("SELECT role,active,requires_access_policy FROM users WHERE id=? AND firm_id=?",
                       (uid, firm)).fetchone()
    if not target:
        raise HTTPException(404, "Firm member unavailable")
    role, active, required = target
    version, scope, actions = policy(c, uid, required)
    admin = role == "admin"
    administration = confidential = False
    if admin:
        version, administration, confidential = limits(c, uid)
        scope, actions = "all", None
    allowed = set(ACTIONS if actions is None else actions)
    if scope == "selected":
        allowed.discard("cases.create")
    if role == "junior":
        allowed.discard("research.approve")
    if not active:
        allowed.clear()
    memberships = [dict(r) for r in c.execute(
        "SELECT m.case_id,m.role FROM members m JOIN cases cs ON cs.id=m.case_id "
        "WHERE cs.firm_id=? AND m.user_id=? ORDER BY m.case_id", (firm, uid))]
    visible = []
    if "cases.view" in allowed:
        visible = [r[0] for r in c.execute(
            "SELECT id FROM cases WHERE firm_id=? AND (? OR id IN "
            "(SELECT case_id FROM effective_members WHERE user_id=?)) ORDER BY id",
            (firm, admin, uid))]
    return dict(user_id=uid, firm_id=firm, role=role, active=bool(active), version=version,
                scope=scope, inherited=actions is None, actions=sorted(allowed),
                administrator=bool(administration and active), confidential=bool(confidential and active),
                memberships=memberships, effective_case_ids=visible,
                case_ids=[r[0] for r in c.execute(
                    "SELECT case_id FROM access_cases WHERE user_id=? ORDER BY case_id", (uid,))],
                future_client_ids=[r[0] for r in c.execute(
                    "SELECT client_id FROM access_clients WHERE user_id=? ORDER BY client_id", (uid,))])


def audit(c, actor, uid, before, after):
    c.execute("INSERT INTO access_audit(firm_id,actor,target,before_json,after_json) VALUES(?,?,?,?,?)",
              (actor["firm_id"], actor["id"], uid, json.dumps(before), json.dumps(after)))


def replace(c, actor, uid, change):
    firm = actor["firm_id"]
    before = describe(c, uid, firm)
    if uid == actor["id"] or before["role"] == "admin":
        raise HTTPException(403, "Administrator access is reserved")
    if not before["active"] or before["version"] != change.expected_version:
        raise HTTPException(409, "Inactive or stale member")
    validate(change, before["role"])
    selected = set(change.case_ids)
    for cid in selected:
        if not c.execute("SELECT 1 FROM cases WHERE id=? AND firm_id=?", (cid, firm)).fetchone():
            raise HTTPException(404, "Case unavailable")
    for client in change.client_ids:
        if not c.execute("SELECT 1 FROM clients WHERE id=?", (client,)).fetchone():
            raise HTTPException(404, "Client unavailable")
        if not change.include_future:
            selected.update(r[0] for r in c.execute(
                "SELECT id FROM cases WHERE firm_id=? AND client_id=?", (firm, client)))
    c.execute("INSERT INTO access_policies(user_id,scope,actions,version) VALUES(?,?,?,1) "
              "ON CONFLICT(user_id) DO UPDATE SET scope=excluded.scope,actions=excluded.actions,version=version+1",
              (uid, change.scope, json.dumps(sorted(change.actions))))
    c.execute("DELETE FROM access_cases WHERE user_id=?", (uid,))
    c.execute("DELETE FROM access_clients WHERE user_id=?", (uid,))
    c.executemany("INSERT INTO access_cases(user_id,case_id) VALUES(?,?)", [(uid, cid) for cid in selected])
    if change.include_future:
        c.executemany("INSERT INTO access_clients(user_id,client_id) VALUES(?,?)",
                      [(uid, client) for client in change.client_ids])
    after = describe(c, uid, firm)
    audit(c, actor, uid, before, after)
    return after
