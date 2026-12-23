"""Export route-derived OpenAPI inputs with the Phase 2 response contracts. No DB required."""
from copy import deepcopy
import json

from app import app


def obj(required="", **properties):
    schema = {"type":"object", "properties":properties}
    if required:
        schema["required"] = required.split()
        if set(schema["required"]) - properties.keys():
            raise ValueError(required)
    return schema


def array(item):
    return {"type":"array","items":item}


def either(*options):
    return {"anyOf":list(options)}


S, I, B, N, O = ({"type":t} for t in ("string","integer","boolean","null","object"))
NS, NI, FLAG = either(S,N), either(I,N), either(B,{"enum":[0,1]})
OK = obj("ok",ok=B)
SOURCE = obj(id=either(I,S), case_id=NI, document_id=NI, document_version_id=either(S,I,N),
             source_id=either(S,I,N), citation=NS, ref=NS, page=either(S,I,N), sha256=S,
             original_sha256=NS, provenance_sha256=S, review_id=I, verified=B, text=S, source_status=S)
APPROVAL = obj("id status sources", id=I,status={"const":"approved"},sources=array(SOURCE))
REUSE = obj("reused answer sources knowledge_id approved_by provider_independent",reused={"const":True},
            answer=S,sources=array(SOURCE),knowledge_id=I,approved_by=I,provider_independent=B)
LIBRARY = dict(id=I,name=S,category=S,client_id=NI,case_id=NI,version=I,original_sha256=NS)
RECORD = obj("id name category client_id case_id version original_sha256",**LIBRARY)
VERSION = obj("id version",id=I,version=I)
FILE = obj("id version original_file_retained verified",id=I,version=I,sha256=S,
           original_file_retained=B,verified={"const":False})
SESSION = obj("id name role firm_id firms",id=I,name=S,role=S,firm_id=I,firms=array(O),
              platform_roles=array(S),is_demo=B,can_review_legal=B,mfa_enabled=B,mfa_required=B,
              mfa_verified=B,mfa_verified_at=I,mfa_policy_required=B,mfa_enrollment_required=B,
              mfa_verification_required=B)
PROFILE = obj("firm_id name phone address",firm_id=I,name=S,phone=S,address=S)
HEALTH = obj("checks ready_for_test_reminder all_configured",checks=array(O),
             ready_for_test_reminder=B,all_configured=B)
CODES = obj("recovery_codes recovery_codes_remaining warning",recovery_codes=array(S),
            recovery_codes_remaining=I,warning=S,mfa_enabled=B)
CLIENT = obj("id name matters can_edit",id=I,name=S,phone=NS,address=NS,email=NS,notes=NS,
             created_at=S,updated_at=S,matters=array(O),can_edit=B)
PREF = obj("preferred_view density font_size sidebar_expanded",user_id=I,preferred_view=S,density=S,
           font_size=I,sidebar_expanded=B,updated_at=S)
REMINDERS = "email_enabled deadline_7_days deadline_3_days deadline_1_day deadline_day_of deadline_overdue session_day_of task_reminders"
ALERTS = obj(REMINDERS,**{name:B for name in REMINDERS.split()},ok=B)
VIEW = obj("id name filters pinned",id=I,name=S,filters=O,pinned=FLAG)
MEETING = obj("id case_id title starts_at ends_at",id=I,case_id=I,title=S,starts_at=S,ends_at=S,
              created_by=I,assignee=NI,location=S,notes=S,status=S,priority=S,related_hearing_id=NI)
CONTACT = obj("id case_id name",id=I,case_id=I,name=S,phone=S,notes=S,role=S,email=S)
STAGE = obj("id case_id stage_type",id=I,case_id=I,stage_type=S,stage_order=I,proceeding_name=S,
            case_number=S,case_year=S,circuit=S,court=S)
CONVERSATION = obj("id title",id=I,title=S,created_at=S,updated_at=S,user_id=I,firm_id=I,
                   messages=array(obj("id role content",id=I,role=S,content=S,sources=array(O),
                                      answer_id=S,result=O,created_at=S)))
RATING = obj("rating_id answer_id rating",rating_id=I,answer_id=S,rating=S,cited_article_accuracy=S,
             expected_article_ids=array(S),answerable=either(B,N),notes=S,benchmark_ready=B)
DELETION = obj("document_id request_id status",document_id=I,request_id=I,status=S)
ORIGINAL = obj("document_id sha256 chunks",document_id=I,sha256=S,chunks=I,ocr_used=B,text_status=S,
               ocr_warning=NS,original_file_retained=B)
PAGE = dict(total=I,limit=I,offset=I)
RESPONSES = {}


def register(names, schema):
    for name in names.split():
        RESPONSES[name] = schema


register("login switch_firm current_session",SESSION)
register("logout",obj("ok",ok=B,audit_warning=B))
MATTER = dict(id=I,client_id=NI,title=S,client=S,status=S,stage=NS,court=NS,
              case_number=NS,circuit=NS,opposing_party=NS)
SUMMARY = obj("id title client open_tasks done_tasks",**MATTER,open_tasks=I,done_tasks=I)
register("cases",array(SUMMARY))
register("search_cases",obj("items total limit offset",items=array(SUMMARY),**PAGE))
register("new_case",obj("id client_id",id=I,client_id=I))
register("case",obj("id title client members tasks sessions litigation_stages docs notes deadlines fees events",
    **MATTER,members=array(obj("user_id role name",user_id=I,role=S,name=S)),
    tasks=array(O),sessions=array(O),litigation_stages=array(STAGE),notes=array(O),
    deadlines=array(O),fees=array(O),events=array(O),docs=array(obj("document_id name original_available",
        document_id=I,name=S,original_available=FLAG,sha256=NS,content_type=NS,byte_size=NI,
        extraction_status=NS,saved_classification=NS,classification_version=NI))))
register("get_firm_profile update_firm_profile",PROFILE)
register("setup_health",HEALTH)
register("setup_first_run",obj("firm_id checklist completed total health",firm_id=I,is_demo=B,
    checklist=array(O),completed=I,total=I,first_case_id=NI,firm_profile=PROFILE,health=HEALTH,
    onboarding_started_at=I,onboarding_completed_at=NI,onboarding_completion_seconds=NI))
register("send_setup_test_reminder",obj("status",status=S,message_ar=S,message_en=S,error_code=NS,health=HEALTH))
register("mfa_enroll mfa_reenroll",obj("secret otpauth_uri expires_in_seconds warning",
    secret=S,otpauth_uri=S,expires_in_seconds=I,warning=S))
register("mfa_disable",obj("mfa_enabled message",mfa_enabled=B,message=S))
register("change_password",obj("ok sessions_revoked login_required",ok=B,sessions_revoked=B,login_required=B,audit_warning=B))
register("mfa_confirm mfa_rotate_recovery_codes",CODES)
register("mfa_verify",obj("mfa_verified factor",mfa_verified=B,factor=S,recovery_codes_remaining=I))
register("request_account_recovery consume_account_recovery",obj("message",message=S))
ACCESS = obj("user_id firm_id role active version scope inherited actions administrator confidential memberships effective_case_ids case_ids future_client_ids",
    user_id=I,firm_id=I,role=S,active=B,version=I,scope=S,inherited=B,actions=array(S),
    administrator=B,confidential=B,memberships=array(obj("case_id role",case_id=I,role=NS)),
    effective_case_ids=array(I),case_ids=array(I),future_client_ids=array(I))
register("my_access read_access preview_access write_access set_admin_limits",ACCESS)
register("access_catalog",obj("actions scopes reserved routes",actions=array(S),scopes=array(S),reserved=array(S),routes=O))
register("access_history",array(obj("id firm_id actor target occurred_at before_json after_json",
    id=I,firm_id=I,actor=I,target=I,occurred_at=S,before_json=S,after_json=S)))
register("add_member remove_member",OK)
register("search_clients",obj("items", items=array(obj("id name",id=I,name=S))))
register("users",array(obj("id name role",id=I,name=S,email=S,role=S,active=FLAG)))
register("create_firm_invitation revoke_firm_invitation",obj("invitation_id status",invitation_id=I,status=S,expires_at=I))
register("list_firm_invitations",obj("invitations",invitations=array(obj("id email role status",id=I,
    email=S,role=S,status=S,invited_by_user_id=I,created_at=I,expires_at=I))))
register("accept_invitation_new_identity accept_invitation_existing_identity",obj("accepted firm_id role",accepted=B,firm_id=I,role=S))
register("update_firm_member_role enable_user disable_user",obj("ok",ok=B,user_id=I,role=S,changed=B,status=S,membership_suspended=B))
register("get_research_config",obj("provider model endpoint external_processing_approved matter_processing_approved monthly_limit monthly_used api_key_masked",
    provider=S,model=S,endpoint=S,external_processing_approved=FLAG,matter_processing_approved=B,monthly_limit=I,monthly_used=I,api_key_masked=B))
register("put_research_config",obj("ok api_key_masked",ok=B,api_key_masked=B))
register("test_research_config",obj("ok message",ok=B,message=S))
register("submit_review",obj("id status",id=I,status={"const":"pending"}))
register("review_queue",array(obj("id question answer scope sources submitted_by",id=I,question=S,answer=S,
    scope=S,case_id=NI,submitted_by=I,created_at=S,sources=array(SOURCE))))
register("decide_review",either(APPROVAL,obj("status",status={"const":"rejected"})))
register("propose_approved_knowledge",APPROVAL)
register("reuse_approved_knowledge",either(REUSE,obj("reused",reused={"const":False})))
register("knowledge_feedback revoke_approved_knowledge delete_research_conversation delete_schedule_view "
         "put_schedule_preparation patch_schedule_meeting delete_schedule_meeting delete_schedule_contact "
         "new_session patch_case_session",OK)
register("list_research_conversations",array(CONVERSATION))
register("create_research_conversation get_research_conversation rename_research_conversation",CONVERSATION)
register("send_research_message",obj("question answer answer_id",question=S,answer=NS,answer_id=S,
    found=B,abstained=B,message=NS,sources=array(SOURCE),scope=S,case_id=NI,reused=B,knowledge_id=I,
    approved_by=I,provider_independent=B,reuse_question=S,requested_as_of=S))
register("discover_research_metadata",obj("scope query results found",scope=S,query=S,results=array(O),
    found=B,requested_as_of=S,message=NS,warning=S))
register("save_research_to_matter",obj("ok note_id case_id",ok=B,note_id=I,case_id=I,as_of=NS))
register("get_my_answer_rating",obj("answer_id rating",answer_id=S,rating=either(RATING,N)))
register("save_answer_rating",RATING)
register("list_firm_answer_ratings",obj("items total",items=array(O),**PAGE))
register("get_schedule_preferences put_schedule_preferences",PREF)
register("get_reminder_preferences put_reminder_preferences",ALERTS)
register("list_schedule_views",array(VIEW))
register("save_schedule_view update_schedule_view",VIEW)
register("get_schedule_preparation",obj("personal_notes shared_notes checklist document_ids contact_ids reminder",
    personal_notes=S,shared_notes=S,checklist=array(O),document_ids=array(I),contact_ids=array(I),reminder=O))
register("unified_schedule",obj("items total limit offset",items=array(obj("id activity_type case_id activity_date",
    id=I,case_id=I,activity_type=S,activity_date=S,title=NS,case_title=S,status=NS,assignee_id=NI,
    decision=NS,official_note=NS,court=NS,litigation_stage=NS)),**PAGE))
register("list_schedule_meetings",array(MEETING))
register("create_schedule_meeting",MEETING)
register("list_schedule_contacts",array(CONTACT))
register("create_schedule_contact",CONTACT)
register("new_task",obj("id ok",id=I,ok=B))
register("list_litigation_stages",array(STAGE))
register("create_litigation_stage",STAGE)
register("list_case_sessions",array(obj("id case_id date",id=I,case_id=I,date=S,note=NS,decision=NS)))
register("adjourn_case_session",obj("previous_session_id session",previous_session_id=I,session=O))
register("case_session_history",obj("events",events=array(O)))
register("list_clients",array(CLIENT))
register("create_client get_client update_client",CLIENT)
register("create_library_document move_library_document",VERSION)
register("upload_library_original import_library_text",FILE)
register("search_library",obj("items",items=array(RECORD)))
register("read_library_document",obj("id name text version",text=S,**LIBRARY))
register("doc upload",ORIGINAL)
register("original_transfer_history",obj("document_id case_id version sha256 events",document_id=I,
    case_id=I,version=I,sha256=S,legal_hold=FLAG,state=S,purged_at=NS,events=array(obj(
    "version source_case destination_case actor sha256",version=I,source_case=I,destination_case=I,
    actor=I,sha256=S,created_at=S,document_id=I))))
register("library_history",obj("id version original_sha256 events",id=I,version=I,original_sha256=NS,
    events=array(obj("version actor category",id=I,document_id=I,version=I,actor=I,case_id=NI,
    client_id=NI,category=S,created_at=S))))
register("transfer_original",obj("document_id case_id version sha256",document_id=I,case_id=I,version=I,sha256=S))
register("search_accessible_documents",obj("items total limit offset",items=array(O),statuses=array(S),**PAGE))
register("search_accessible_document_text",obj("items total limit offset",items=array(O),library_items=array(RECORD),warning=S,**PAGE))
register("get_document_classification save_document_classification",obj("document_id classification",document_id=I,
    classification=either(O,N),events=array(O),saved=B,can_edit=B))
register("list_document_chunks",obj("document_id name chunks",document_id=I,name=S,chunks=array(O),
    extraction_status=NS,ocr_used=B,intelligence=O,warning=S))
register("list_document_reviews",obj("document_id reviews",document_id=I,reviews=array(O)))
register("review_document_chunk",obj("review_id document_id chunk_id outcome",review_id=I,document_id=I,
    chunk_id=I,outcome=S,text_updated=B,page_reference=NS,source_page_verified=B,warning=S))
register("set_original_document_legal_hold release_original_document_legal_hold",obj("document_id legal_hold",
    document_id=I,legal_hold=B,hold_set_at=NS,hold_released_at=NS))
register("request_original_document_deletion approve_original_document_deletion",DELETION)
register("list_original_document_legal_hold_events list_original_document_deletion_requests",
         obj("document_id total",document_id=I,events=array(O),requests=array(O),truncated=B,**PAGE))

MEDIA = {"download_library_original":["application/octet-stream"],
         "download_original_document":["application/octet-stream"],
         "preview_library_original":["application/pdf","text/html"],
         "preview_original_document":["application/pdf","text/html"],
         "printable_hearing_sheet":["text/html"], "export_schedule_csv":["text/csv"],
         "export_firm_answer_ratings_csv":["text/csv"]}


def export():
    spec = deepcopy(app.openapi())
    spec["components"].setdefault("securitySchemes",{}).update({
        "officeSession":{"type":"apiKey","in":"cookie","name":"lc_session"},
        "csrf":{"type":"apiKey","in":"header","name":"X-CSRF-Token",
                "description":"Copy the current lc_csrf cookie. Never persist it."},
    })
    paths = {}
    remaining = set(RESPONSES) | set(MEDIA)
    for route in app.routes:
        if getattr(route, "name", None) not in remaining:
            continue
        remaining.remove(route.name)
        for method in route.methods:
            operation = spec["paths"][route.path][method.lower()]
            paths.setdefault(route.path,{})[method.lower()] = operation
            if route.path in {"/login","/invitations/accept/new",
                              "/account/recovery/request","/account/recovery/consume"}:
                operation["security"] = []
            else:
                auth = {"officeSession":[]}
                if method != "GET":
                    auth["csrf"] = []
                operation["security"] = [auth]
            responses = operation["responses"]
            success = responses[str(route.status_code or 200)]
            if route.name in MEDIA:
                success["content"] = {mime:{"schema":{"type":"string","format":"binary"}}
                                      for mime in MEDIA[route.name]}
            else:
                success["content"] = {"application/json":{"schema":RESPONSES[route.name]}}
            for code, description in {401:"Sign in",403:"Forbidden",404:"Unavailable",409:"Conflict",
                                      413:"Size limit",415:"Unsupported file",422:"Validation",
                                      429:"Rate limited",502:"Provider error",503:"Service unavailable"}.items():
                responses[str(code)] = {"description":description,"content":{"application/json":{
                    "schema":obj(detail=either(S,array(O),O),message=S)}}}
    if remaining:
        raise RuntimeError(f"Unknown handlers: {sorted(remaining)}")
    spec["paths"] = paths
    return spec


if __name__ == "__main__":
    print(json.dumps(export(),ensure_ascii=False,indent=2))
