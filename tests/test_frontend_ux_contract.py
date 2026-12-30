"""Regression checks for the Arabic-first single-page frontend's accessibility contract."""
from pathlib import Path
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / "static" / "design-tokens.css").read_text(encoding="utf-8")
HTML = (ROOT / "static" / "index.html").read_text(encoding="utf-8") + "\n" + CSS

class FrontendUXContractTests(unittest.TestCase):

    def test_library_source_expansion_rechecks_matter_version_and_text(self):
        start = HTML.index("const cards=hits.map((hit,index)=>")
        view = HTML[start:HTML.index("const send=makeBtn", start)]
        for guard in ("request!==excerptRequest", "case_id!==Number(matterSelect.value)",
                      "doc.case_id!==case_id", "doc.version!==hit.version",
                      "doc.text.slice(hit.offset,hit.offset+hit.text.length)!==hit.text"):
            self.assertLess(view.index(guard), view.index("quote.replaceChildren"))
        self.assertIn("catch(error){if(request===excerptRequest)clearExcerpts()", view)
        self.assertNotIn("innerHTML", view)

    def test_working_copy_editor_is_named_and_scrolls_to_annotation(self):
        start = HTML.index("const draft=()=>", HTML.index("async function fileWorkspace("))
        editor = HTML[start:HTML.index("list.hidden=true", start)]
        for value in ("Working copy name", "Working copy text", "نص نسخة العمل",
                      "work.scrollIntoView", "content.scrollTop=content.scrollHeight"):
            self.assertIn(value, editor)

    def test_legal_research_workspace_names_egyptian_jurisdiction(self):
        self.assertIn("Verified Egyptian law", HTML)
        self.assertIn("القانون المصري المتحقق", HTML)
        self.assertNotIn("Research UK law with source-backed AI assistance.", HTML)

    def test_legacy_verified_tier_does_not_create_lawyer_verified_badge(self):
        badge = HTML[HTML.index("const trustTierBadge="):HTML.index("const resetInspector=")]
        self.assertIn("lawyer_verified:", badge)
        self.assertNotIn(",verified:[", badge)
        self.assertIn("const item=labels[tier]||labels.unverified", badge)

    def test_source_badge_uses_backend_trust_tier_without_client_side_escalation(self):
        start = HTML.index("for(const [i,s] of m.sources.entries())")
        end = HTML.index("const sourceQuestion", start)
        answer_sources = HTML[start:end]
        self.assertIn("src.append(trustTierBadge(s.trust_tier))", answer_sources)
        self.assertNotIn("recordedLawyerApproval", answer_sources)
        self.assertNotIn("trustTierBadge('lawyer_verified')", answer_sources)
        self.assertNotIn("review_type==='lawyer_approval'", answer_sources)

    def test_source_inspector_uses_precise_verified_operative_label(self):
        inspector = HTML[HTML.index("const inspectSource="):HTML.index("const suggestCorrection=")]
        self.assertIn("verified_operative_text:LANG==='ar'?'نص ساري متحقق منه':'Verified operative text'", inspector)
        self.assertNotIn("verified_operative_text:LANG==='ar'?'متحقق':'Verified'", inspector)
        self.assertIn("This label reflects recorded provenance, review, and date checks; verify the official text before relying on it.", inspector)

    def test_matter_csv_import_uses_strict_utf8_decoder(self):
        self.assertIn("new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer())", HTML)
        self.assertIn("The file must use valid UTF-8 encoding", HTML)
        cases_page = HTML[HTML.index("async function casesPage(){"):HTML.index("\nasync function corpusCoverage()")]
        self.assertNotIn("csv:await file.text()", cases_page)

    def test_firm_mfa_policy_controls_are_visible_and_accessibly_named(self):
        self.assertIn("Firm MFA policy", HTML)
        self.assertIn("Require MFA for firm administrators", HTML)
        self.assertIn("Require MFA for everyone in the firm", HTML)
        self.assertIn("/admin/security-policy", HTML)
        self.assertIn("'aria-label':uiText('إلزام مسؤولي المكتب بتفعيل المصادقة'", HTML)
        self.assertIn("const session=await api('/session')", HTML)
        self.assertIn("if(ME.mfa_enrollment_required){mfaEnrollmentPage();return}", HTML)
        self.assertIn("if(ME.mfa_verification_required){mfaChallengePage();return}", HTML)
        self.assertIn("function mfaFirmSwitcher()", HTML)
        self.assertEqual(HTML.count("const firmSwitcher=mfaFirmSwitcher();if(firmSwitcher)card.append(firmSwitcher)"), 2)

    def test_billing_payment_validation_focuses_and_marks_invalid_field(self):
        billing = HTML[HTML.index("async function billingPage(){"):HTML.index("async function platformBillingPage(){")]
        self.assertIn("amount.setAttribute('aria-label'", billing)
        self.assertIn("reference.setAttribute('aria-label'", billing)
        self.assertIn("invalid.setAttribute('aria-invalid','true')", billing)
        self.assertIn("invalid.focus()", billing)
        self.assertIn("amount.removeAttribute('aria-invalid')", billing)
        self.assertIn("reference.removeAttribute('aria-invalid')", billing)

    def test_task_filter_summary_announces_result_count(self):
        tasks = HTML[HTML.index("async function tasksPage(){"):HTML.index("async function calendarPage(){")]
        self.assertIn("summary=h('div',{className:'mut',role:'status','aria-live':'polite','aria-atomic':'true'})", tasks)
        self.assertIn("summary.textContent=rows.length", tasks)

    def test_tasks_and_calendar_search_use_named_native_search_controls(self):
        tasks = HTML[HTML.index("async function tasksPage(){"):HTML.index("function calendarPage(){")]
        calendar = HTML[HTML.index("async function schedulePage("):HTML.index("function agendaPage()")]
        self.assertIn("function calendarPage(){return schedulePage('hearing','calendar')}", HTML)
        self.assertIn("row.official_note?.split", calendar)
        self.assertIn("type:'search'", tasks)
        self.assertIn("'aria-label':uiText('بحث في المهام أو القضايا'", tasks)
        self.assertIn("type:'search'", calendar)
        self.assertIn("'aria-label':uiText('بحث في عنوان العنصر أو القضية'", calendar)

    def test_document_upload_queue_is_explicitly_associated_with_picker_button(self):
        documents = HTML[HTML.index("async function documentsPage(){"):HTML.index("async function",HTML.index("async function documentsPage(){")+1)]
        self.assertIn("uploadButton.setAttribute('aria-controls','document-upload-results')", documents)
        self.assertIn("uploadResults.id='document-upload-results'", documents)
        self.assertIn("role:'list','aria-live':'polite'", documents)

    def test_document_upload_queue_explains_ocr_partial_and_original_storage_outcomes(self):
        documents = HTML[HTML.index("async function documentsPage(){"):HTML.index("async function",HTML.index("async function documentsPage(){")+1)]
        self.assertIn("textStatus==='ocr_unverified'", documents)
        self.assertIn("textStatus==='partial_text_ocr_unavailable'", documents)
        self.assertIn("result.original_file_retained===false", documents)
        self.assertIn("OCR capacity is temporarily busy", documents)
        self.assertIn("Original-file storage is unavailable", documents)
        self.assertIn("Upload service is temporarily unavailable", documents)

    def test_client_profile_email_field_uses_native_email_input_semantics(self):
        profile_form = HTML[HTML.index("async function clientProfileForm("):HTML.index("\nasync function clients(initialQuery='')")]
        self.assertIn("type:key==='email'?'email':key==='phone'?'tel':undefined", profile_form)
        self.assertIn("autocomplete:key==='email'?'email':key==='phone'?'tel':undefined", profile_form)

    def test_client_profile_required_name_has_associated_accessible_error(self):
        profile_form = HTML[HTML.index("async function clientProfileForm("):HTML.index("\nasync function clients(initialQuery='')")]
        self.assertIn("id:'client-profile-name-error'", profile_form)
        self.assertIn("inputs.name.setAttribute('aria-describedby',nameError.id)", profile_form)
        self.assertIn("inputs.name.setAttribute('aria-invalid','true')", profile_form)
        self.assertIn("nameError.hidden=false", profile_form)
        self.assertIn("inputs.name.removeAttribute('aria-invalid')", profile_form)
        self.assertIn("key==='name'?nameError:null", profile_form)

    def test_feedback_fields_have_labels_and_associated_validation_errors(self):
        feedback_form = HTML[HTML.index("async function feedbackPage()"):HTML.index("\nconst whatsappReminder=")]
        self.assertIn("id:'feedback-title-error'", feedback_form)
        self.assertIn("id:'feedback-message-error'", feedback_form)
        self.assertIn("title.setAttribute('aria-describedby',titleError.id)", feedback_form)
        self.assertIn("message.setAttribute('aria-describedby',messageError.id)", feedback_form)
        self.assertIn("field.setAttribute('aria-invalid','true')", feedback_form)
        self.assertIn("field.removeAttribute('aria-invalid')", feedback_form)
        self.assertIn("textContent:ar?'عنوان الملاحظة':'Feedback title'", feedback_form)
        self.assertIn("textContent:ar?'تفاصيل الملاحظة':'Feedback details'", feedback_form)

    def test_account_password_and_invitation_controls_have_persistent_labels(self):
        self.assertIn("currentPasswordField=h('label'", HTML)
        self.assertIn("newPasswordField=h('label'", HTML)
        self.assertIn("confirmPasswordField=h('label'", HTML)
        self.assertIn("currentPasswordField,newPasswordField,confirmPasswordField,passwordSubmit", HTML)
        self.assertIn("emailField=h('label'", HTML)
        self.assertIn("},emailField,role,submit)", HTML)


    def test_source_inspector_exposes_firm_document_provenance_and_matter_handoff(self):
        inspector = HTML[HTML.index("const inspectSource="):HTML.index("const suggestCorrection=")]
        self.assertIn("source.document_sha256", inspector)
        self.assertIn("source.document_extraction_status", inspector)
        self.assertIn("source.document_ocr_used===true||source.document_ocr_used===1", inspector)
        self.assertIn("source.document_original_available===true||source.document_original_available===1", inspector)
        self.assertIn("source.scope==='firm_documents'", inspector)
        self.assertIn("window.DOCUMENT_REVIEW_TARGET=hasExactChunk?{caseId:matterCaseId,documentId:matterDocumentId,chunkId:String(rawChunkId)}:null", inspector)
        self.assertIn("PAGE='cases';TAB='docs';view(matterCaseId)", inspector)
        self.assertIn("Open document and passage", inspector)
        self.assertIn("Open matter documents", inspector)

    def test_source_inspector_preserves_document_page_and_confidence_provenance(self):
        inspector = HTML[HTML.index("const inspectSource="):HTML.index("const suggestCorrection=")]
        self.assertIn("const pageLocation=[source.page_number,source.page,p.page_number,p.page]", inspector)
        self.assertIn("The recorded page reference has not been independently checked against the original file.", inspector)
        self.assertIn("مرجع الصفحة المسجل لم تتم مطابقته بصورة مستقلة مع الملف الأصلي.", inspector)
        self.assertIn("source.text_location||p.text_location||source.location||p.location", inspector)
        self.assertIn("source.confidence??p.confidence", inspector)
        self.assertIn("Recorded confidence: ", inspector)

    def test_source_inspector_exposes_stable_matter_document_traceability_when_available(self):
        inspector = HTML[HTML.index("const inspectSource="):HTML.index("const suggestCorrection=")]
        self.assertIn("source.document_id??source.documentId??source.original_document_id??p.document_id??p.documentId??p.original_document_id", inspector)
        self.assertIn("source.case_id??source.matter_id??p.case_id??p.matter_id", inspector)
        self.assertIn("source.sha256||source.file_sha256||p.sha256||p.file_sha256", inspector)
        self.assertIn("const chunkRecordId=source.chunk_id??source.id??p.chunk_id", inspector)
        self.assertIn("Document record ID: ", inspector)
        self.assertIn("Chunk ID: ", inspector)
        self.assertIn("Matter ID: ", inspector)
        self.assertIn("Original file SHA-256: ", inspector)
        self.assertIn("source.document_ocr_used===true||source.document_ocr_used===1", inspector)
        self.assertIn("This passage was extracted with OCR; compare it with the original page before relying on it.", inspector)
        self.assertIn("No retained original copy is currently available in private storage for this document.", inspector)

    def test_matter_original_download_requires_retention_and_same_matter_authorization(self):
        inspector = HTML[HTML.index("const inspectSource="):HTML.index("const suggestCorrection=")]
        self.assertIn("const canDownloadMatterOriginal=hasMatterDocumentIdentity&&(source.document_original_available===true||source.document_original_available===1)", inspector)
        self.assertIn("if(canDownloadMatterOriginal)", inspector)
        self.assertIn("fetch('/cases/'+matterCaseId+'/docs/'+matterDocumentId+'/original',{credentials:'same-origin'})", inspector)
        self.assertIn("response.status===401", inspector)
        self.assertIn("response.status===404", inspector)
        self.assertIn("response.status===423", inspector)
        self.assertIn("response.status===503", inspector)
        self.assertIn("download:String(documentName||'original-document')", inspector)

    def test_one_shot_document_passage_target_is_opened_and_cleared(self):
        self.assertIn("card.dataset.chunkId=String(chunk.id)", HTML)
        self.assertIn("reviewTarget&&Number(reviewTarget.caseId)===Number(id)", HTML)
        self.assertIn("Promise.resolve().then(()=>toggle.click())", HTML)
        self.assertIn("targetCard.focus({preventScroll:true})", HTML)
        self.assertIn("targetCard.scrollIntoView", HTML)
        self.assertIn("window.DOCUMENT_REVIEW_TARGET=null;TAB=key;again()", HTML)
        self.assertIn("PAGE='cases';window.DOCUMENT_REVIEW_TARGET=null;globalSearchResults.replaceChildren();view(item.id)", HTML)
        self.assertIn("reviewRequest++;if(window.DOCUMENT_REVIEW_TARGET", HTML)
        self.assertIn("window.DOCUMENT_REVIEW_TARGET=null;\n  body.append", HTML)

    def test_primary_navigation_and_main_content_have_landmarks_and_skip_link(self):
        self.assertIn("className:'skip-link'", HTML)
        self.assertIn("h('nav',{className:'primary-nav','aria-label':", HTML)
        self.assertIn("h('main',{id:'main',tabIndex:-1,'aria-label':title}", HTML)
        self.assertIn("'aria-current':PAGE===id?'page':null", HTML)

    def test_mobile_language_switch_meets_44px_touch_target(self):
        self.assertIn("#side .lang-switch button { width: auto; min-width: 78px; min-height: 44px;", HTML)

    def test_case_discovery_uses_server_search_and_bounded_pagination(self):
        self.assertIn("/cases/search?", HTML)
        self.assertIn("limit:String(limit)", HTML)
        self.assertIn("offset:String(offset)", HTML)
        self.assertIn("previous.disabled=offset===0", HTML)
        self.assertIn("next.disabled=offset+limit>=total", HTML)

    def test_matter_csv_import_is_admin_only_and_bounded(self):
        self.assertIn("/cases/import.csv", HTML)
        self.assertIn("ME.role==='admin'", HTML)
        self.assertIn("accept:'.csv,text/csv'", HTML)
        self.assertIn("file.size>1000000", HTML)

    def test_case_team_tab_shows_workload_counts_and_unassigned_tasks(self):
        self.assertIn("Team workload", HTML)
        self.assertIn("open tasks", HTML)
        self.assertIn("completed tasks", HTML)
        self.assertIn("Unassigned tasks", HTML)
        self.assertIn("c.tasks.filter(task=>Number(task.assignee)===Number(member.user_id))", HTML)

    def test_arabic_ui_review_catalog_covers_source_literals(self):
        catalog_path = ROOT / "static" / "ar-ui-review.json"
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        entries = catalog["entries"]
        reviewed = {entry["arabic"] for entry in entries}
        self.assertEqual(catalog["entry_count"], len(entries))
        self.assertGreaterEqual(len(entries), 800)
        self.assertEqual(len(reviewed), len(entries))
        ids = {entry["id"] for entry in entries}
        self.assertEqual(len(ids), len(entries))
        self.assertTrue(all(
            isinstance(entry["source_lines"], list)
            and len(entry["source_lines"]) >= 1
            and all(isinstance(line, int) and line >= 1 for line in entry["source_lines"])
            and entry["source_lines"] == sorted(set(entry["source_lines"]))
            for entry in entries
        ))
        self.assertTrue(all(entry["review_status"] == "pending_native_review" for entry in entries))

        source = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
        # Skip one JavaScript normalization function whose regex literals contain
        # quote characters; its Arabic user-facing errors are asserted in catalog.
        numeric_start = source.index("const egpToPiasters=raw=>{")
        numeric_end = source.index("\n};", numeric_start) + 3
        source = source[:numeric_start] + source[numeric_end:]
        for message in ("تحقق من فواصل الآلاف في المبلغ", "أدخل مبلغاً صحيحاً حتى قرشين عشريين", "المبلغ خارج النطاق المسموح"):
            self.assertIn(message, reviewed)
        found = set()
        index = 0
        while index < len(source):
            quote = source[index]
            if quote not in ("'", '"', "`"):
                index += 1
                continue
            index += 1
            value = []
            while index < len(source):
                char = source[index]
                if char == "\\":
                    value.append(char)
                    if index + 1 < len(source):
                        value.append(source[index + 1])
                        index += 2
                    else:
                        index += 1
                    continue
                if char == quote:
                    index += 1
                    break
                value.append(char)
                index += 1
            literal = "".join(value).strip()
            # This lightweight scanner is not a JavaScript lexer: regex literals
            # containing quote characters can otherwise be mistaken for UI copy.
            if literal.startswith(").replace(/") or literal.startswith(").trim().replace(/[٠-٩۰-۹]"):
                continue
            if re.search(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]", literal) and literal:
                found.add(literal)

        markup = re.sub(r"<script[^>]*>.*?</script>|<style[^>]*>.*?</style>", "", source, flags=re.S)
        for node in re.findall(r">([^<>]+)<", markup):
            node = node.strip()
            if re.search(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]", node) and node:
                found.add(node)
        missing = sorted(found - reviewed)
        self.assertEqual(missing, [], "Arabic UI literals missing from static/ar-ui-review.json")

    def test_skip_link_and_main_landmark_are_present(self):
        self.assertIn("className:'skip-link'", HTML)
        self.assertIn("id:'main',tabIndex:-1", HTML)
        self.assertIn("aria-label':navLabel('التنقل الرئيسي','Primary navigation')", HTML)

    def test_local_browser_reminders_are_opt_in_and_privacy_preserving(self):
        self.assertIn("Enable reminders", HTML)
        self.assertIn("Notification.requestPermission()", HTML)
        self.assertIn("lc_local_reminder_sent_", HTML)
        self.assertIn("They do not run after the browser closes", HTML)
        self.assertIn("notifications never include case names", HTML)
        self.assertIn("15*60*1000", HTML)

    def test_admin_audit_export_entrypoint_is_present(self):
        self.assertIn("/audit/security-events.csv", HTML)
        self.assertIn("Download security audit CSV", HTML)
        self.assertIn("تصدير سجل الأمان", HTML)

    def test_primary_navigation_uses_native_buttons_and_announces_current_page(self):
        self.assertIn("h('button',{type:'button',className:PAGE===id?'on':'','aria-current':PAGE===id?'page':null", HTML)
        self.assertNotIn("role:'button',tabIndex:0,'aria-current':PAGE===id?'page':null", HTML)
        self.assertIn("#side .primary-nav button:focus-visible", HTML)
        self.assertIn("#side .primary-nav button.on", HTML)

    def test_language_switch_rerenders_every_primary_workspace(self):
        switch = HTML[HTML.index("function switchLanguage()"):HTML.index("\nconst languageObserver")]
        for page in ("dash", "clients", "cases", "tasks", "calendar", "law", "coverage", "review", "settings"):
            self.assertIn("PAGE==='" + page + "'", switch)
        self.assertIn("if(!ME.id){login(AUTH_MODE)", switch)

    def test_case_tabs_summary_team_and_activity_follow_selected_language(self):
        self.assertIn("uiText('الملخص','Summary')", HTML)
        self.assertIn("uiText('الحالة: ','Status: ')", HTML)
        self.assertIn("uiText('جلسة','Hearing')", HTML)
        self.assertIn("uiText(RL[m.role]||m.role,m.role==='lead'?'Lead':m.role==='associate'?'Associate':'Junior')", HTML)
        self.assertIn("uiText('إزالة هذا العضو من القضية؟','Remove this member from the case?')", HTML)
        self.assertIn("toLocaleString(LANG==='ar'?'ar-EG':'en-US'", HTML)

    def test_document_review_workflow_labels_follow_selected_language(self):
        self.assertIn("uiText('اعتماد النص المستخرج','Accept extracted text')", HTML)
        self.assertIn("uiText('يحتاج إعادة فحص','Needs recheck')", HTML)
        self.assertIn("uiText('حفظ التصحيح','Save correction')", HTML)
        self.assertIn("uiText('النص المستخرج — للقراءة فقط','Extracted text — read only')", HTML)
        self.assertIn("uiText('نص OCR غير متحقق','OCR text not verified')", HTML)
        self.assertIn("uiText('جارٍ تحميل المقاطع…','Loading text chunks…')", HTML)
        self.assertIn("uiText('PDF وDOCX فقط · 15 ميجابايت كحد أقصى لكل ملف','PDF and DOCX only · 15 MB maximum per file')", HTML)

    def test_case_detail_inputs_and_validation_follow_selected_language(self):
        self.assertIn("uiText('رقم القضية','Case number')", HTML)
        self.assertIn("uiText('مهمة جديدة','New task')", HTML)
        self.assertIn("uiText('ملاحظة (المحكمة، الدائرة، الغرض)','Note (court, circuit, purpose)')", HTML)
        self.assertIn("uiText('نوع الموعد (استئناف، طعن، تقديم مستند...)','Deadline type (appeal, challenge, filing...)')", HTML)
        self.assertIn("uiText('وصف الأتعاب','Fee description')", HTML)
        self.assertIn("uiText('الإجمالي ','Total ')", HTML)
        self.assertIn("uiText('أدخل نوع الموعد وتاريخه','Enter the deadline type and date')", HTML)

    def test_new_case_and_client_views_follow_selected_language(self):
        self.assertIn("uiText('عنوان القضية','Case title')", HTML)
        self.assertIn("uiText('حفظ القضية','Save case')", HTML)
        self.assertIn("uiText('العملاء','Clients')", HTML)
        self.assertIn("uiText('فحص أولي لتعارض المصالح','Preliminary conflict check')", HTML)
        self.assertIn("uiText('أدخل حرفين على الأقل','Enter at least two characters')", HTML)
        self.assertIn("uiText('بدون مرحلة','No stage')", HTML)

    def test_modal_traps_keyboard_focus_and_restores_opener(self):
        self.assertIn("function closeModal(overlay)", HTML)
        self.assertIn("overlay.__focusReturn=opener", HTML)
        self.assertIn("if(e.key!=='Tab')return", HTML)
        self.assertIn("focusables[focusables.length-1]", HTML)
        self.assertIn("last.focus()", HTML)
        self.assertIn("if(opener&&opener.isConnected&&typeof opener.focus==='function')opener.focus()", HTML)

    def test_modal_escape_and_reduced_motion_support(self):
        self.assertIn("document.addEventListener('keydown'", HTML)
        self.assertIn("e.key==='Escape'", HTML)
        self.assertIn("@media(prefers-reduced-motion:reduce)", HTML)

    def test_research_scope_is_explicit_and_metadata_discovery_is_separate(self):
        self.assertIn("value:'verified_corpus'", HTML)
        self.assertIn("value:'firm_documents'", HTML)
        self.assertIn("value:'metadata_only'", HTML)
        self.assertIn("'/research/discover'", HTML)
        self.assertIn("Select a matter to search firm documents", HTML)

    def test_element_helper_sets_aria_data_and_role_attributes(self):
        self.assertIn("key==='role'||key.startsWith('aria-')||key.startsWith('data-')", HTML)
        self.assertIn("e.setAttribute(key,String(value))", HTML)
        self.assertIn("if(value!=null)e.setAttribute", HTML)

    def test_corpus_review_navigation_matches_server_authorization(self):
        self.assertIn("...(ME.can_review_legal?[['coverage'", HTML)
        self.assertIn("if(!ME.can_review_legal)", HTML)
        self.assertIn('"can_review_legal": _user_can_review_legal', Path("app.py").read_text(encoding="utf-8"))

    def test_corpus_coverage_metrics_have_definitions_and_catalog_drilldowns(self):
        self.assertIn("Count of registered source records, not verified laws.", HTML)
        self.assertIn("Instruments without a registered version record.", HTML)
        self.assertIn("openCatalog('sources')", HTML)
        self.assertIn("openCatalog('documents')", HTML)
        self.assertIn("openCatalog('metadata_only_documents')", HTML)
        self.assertIn("window.COVERAGE_QUEUE_FILTER='all_versions'", HTML)
        self.assertIn("safeHttpsUrl(item.source_page)", HTML)
        self.assertIn("filters.collection_permission", HTML)
        self.assertIn("filters.commercial_reuse_permission", HTML)
        self.assertIn("View sources with permission state ", HTML)
        self.assertIn("openCatalog('sources','',{collection_permission:r.collection_permission||'unknown'", HTML)
        self.assertIn("central_permission_register_blocked_versions", HTML)
        self.assertIn("versions_not_eligible_for_verified_answers", HTML)
        self.assertIn("same source-eligibility gate", HTML)

    def test_corpus_registry_drilldowns_can_search_beyond_the_first_page(self):
        self.assertIn("const openCatalog=async(kind,query='',filters={})=>", HTML)
        self.assertIn("q='+encodeURIComponent(query)", HTML)
        self.assertIn("Search title, ID, or authority", HTML)
        self.assertIn("Search source and instrument registry", HTML)
        self.assertIn("e.key==='Enter'){e.preventDefault();openCatalog(kind,searchInput.value,filters)", HTML)

    def test_review_queue_rejects_unsafe_source_links_and_explains_missing_gates(self):
        self.assertIn("const versionUrl=safeHttpsUrl(v.source_url)", HTML)
        self.assertIn("No safe HTTPS source URL is recorded.", HTML)
        self.assertIn("Gates not met: ", HTML)
        self.assertIn("v.version_permission_evidence", HTML)
        self.assertIn("v.source_permission_evidence", HTML)
        self.assertIn("v.source_permission_register_ready", HTML)
        self.assertIn("v.answer_eligible===true", HTML)
        self.assertIn("central permission register match and rights-evidence URLs", HTML)
        self.assertIn("independent source/lawyer verification is still required", HTML)

    def test_source_status_labels_have_plain_language_explanations_and_original_host(self):
        self.assertIn("const statusDescriptions={", HTML)
        self.assertIn("not independently verified as law", HTML)
        self.assertIn("does not prove no applicable law exists", HTML)
        self.assertIn("sourceHostLabel(recordedSource)", HTML)

    def test_research_highlighting_uses_actual_matched_surface_terms(self):
        self.assertIn("const highlightTerms=(text,question,matchedTerms)=>", HTML)
        self.assertIn("highlightTerms(s.text||'',sourceQuestion,s.matched_terms)", HTML)

    def test_research_empty_state_reads_scope_from_message_result(self):
        research = HTML.split("async function law(){", 1)[1].split("function documentIntelligencePanel", 1)[0]
        self.assertIn("const messageScope=(m.result&&m.result.scope)||m.scope||'unknown'", research)
        self.assertIn("bubble.prepend(emptyReply(messageScope,question))", research)
        self.assertIn("if(m.role==='assistant'&&!empty)bubble.append(answerTabBar", research)
        self.assertIn("evidenceToggle.hidden=!hasEvidence", research)
        self.assertIn("if(latest)turnTools.prepend(actions)", research)
        self.assertIn("extra.append(turnTools", research)
        self.assertNotIn("scopeSelect.value='office'", research)

    def test_research_empty_state_copy_matches_selected_scope(self):
        for text in ("No catalog entry matched.", "No passage matched in this case.",
                     "I couldn’t find verified legal text", "No source was recorded for this answer.",
                     "No passage matched these files.", "Edit question"):
            self.assertIn(text, HTML)
        self.assertIn("emptyReply(office?'office':'firm_documents',q)", HTML)
        self.assertIn("emptyReply('metadata_only',question)", HTML)
        self.assertIn("verified&&(checkingCorpus||!allowed('research.ai'))", HTML)

    def test_research_async_status_and_toasts_are_announced(self):
        self.assertIn('id="toast" role="status" aria-live="polite" aria-atomic="true"', HTML)
        self.assertIn("role:'status','aria-live':'polite','aria-atomic':'true'", HTML)
        self.assertIn("Searching sources…", HTML)
        self.assertIn("Research complete. Review the answer and sources.", HTML)
        self.assertIn("Found '+count+' metadata-only source records.", HTML)

    def test_registered_source_links_show_host_and_reject_url_credentials(self):
        self.assertIn("u.protocol==='https:'&&!u.username&&!u.password", HTML)
        self.assertIn("const sourceHostLabel=v=>", HTML)
        self.assertIn("sourceHostLabel(sourceUrl)", HTML)
        self.assertIn("sourceHostLabel(source)", HTML)
        self.assertIn("rel:'noopener noreferrer'", HTML)

    def test_copy_fallback_checks_result_and_always_removes_temporary_textarea(self):
        self.assertIn("copied=document.execCommand('copy')===true", HTML)
        self.assertIn("finally{t.remove()}", HTML)
        self.assertIn("if(!copied)throw new Error('copy failed')", HTML)

    def test_memo_export_filename_does_not_invent_today_for_missing_or_invalid_date(self):
        export_memo = HTML[HTML.index("const exportMemo="):HTML.index("const renderDiscovery=")]
        self.assertIn("exportDate=typeof raw==='string'", export_memo)
        self.assertIn("&&/^\\d{4}-\\d{2}-\\d{2}$/", export_memo)
        self.assertIn("?raw:'unknown'", export_memo)
        self.assertIn("download:'legal-research-memo-'+exportDate+'.txt'", export_memo)
        self.assertNotIn("setTimeout(()=>URL.revokeObjectURL(url),1000)};document.body.append(a)", export_memo)
        self.assertNotIn("result.requested_as_of||new Date()", export_memo)

    def test_memo_export_uses_recorded_scope_or_unknown_not_current_selector(self):
        memo = HTML[HTML.index("const memoText="):HTML.index("const exportMemo=")]
        self.assertIn("memoScope=typeof result.scope==='string'&&result.scope.trim()?result.scope:'unknown'", memo)
        self.assertIn("rawAsOf=result.requested_as_of", memo)
        self.assertIn("/^\\d{4}-\\d{2}-\\d{2}$/", memo)
        self.assertIn("?rawAsOf:'unknown'", memo)
        self.assertIn("asOf==='unknown'?'- The search as-of date was not recorded; do not infer current legal status.'", memo)
        self.assertIn("'Search scope: '+memoScope", memo)
        self.assertNotIn("scopeSelect.value", memo)
        self.assertIn("Array.isArray(result.sources)?result.sources:[]", memo)
        self.assertIn("typeof source.text==='string'&&source.text.trim()?source.text:'(No passage text recorded; metadata-only result.)'", memo)
        self.assertIn("x&&typeof x==='object'&&!Array.isArray(x)?x:{}", memo)
        self.assertNotIn("x.text||'(No passage text recorded; metadata-only result.)'", memo)
        self.assertIn("firm_documents:'No case-record passages were attached to this answer.'", memo)
        self.assertIn("metadata_only:'No matching source-catalog metadata was returned; this search did not retrieve legal text.'", memo)
        self.assertIn("unknown:'No source records were returned; the search scope was not recorded.'", memo)
        self.assertNotIn("No relevant verified passage was found in this search scope.", memo)

    def test_research_inspector_displays_only_latest_review_events(self):
        self.assertIn("const latestReviewByType=Object.create(null)", HTML)
        self.assertIn("const parseReviewTime=value=>", HTML)
        self.assertIn("Date.parse(raw.replace(' ','T')+'Z')", HTML)
        self.assertIn("const eventTime=parseReviewTime(event.reviewed_at)", HTML)
        self.assertIn("eventTime===previousTime&&eventId>previousId", HTML)
        self.assertIn(":eventId>previousId", HTML)
        self.assertIn("const lawyerApproval=latestReviewByType.lawyer_approval", HTML)
        self.assertIn("Latest recorded lawyer review: ", HTML)
        self.assertIn("const ev=latestReviews.filter(e=>e.evidence_url)", HTML)
        self.assertNotIn("(p.review_evidence||[]).find(e=>e.review_type==='lawyer_approval'&&e.outcome==='pass'", HTML)
        self.assertNotIn("(p.review_evidence||[]).filter(e=>e.outcome==='pass'&&e.evidence_url)", HTML)

    def test_source_inspector_exposes_status_pin_cites_copy_and_memo_actions(self):
        self.assertIn("source_status", HTML)
        self.assertIn("s.article", HTML)
        self.assertIn("Copy citation", HTML)
        self.assertIn("Copy exact passage", HTML)
        self.assertIn("highlightTerms", HTML)
        self.assertIn("document.createTextNode", HTML)
        self.assertIn("Export research memo", HTML)
        self.assertIn("setTimeout(()=>URL.revokeObjectURL(url),1000)", HTML)
        self.assertIn("save-to-matter", HTML)
        self.assertIn("No relevant verified legal text was returned by this verified-corpus search.", HTML)

    def test_multi_firm_switcher_and_corpus_navigation_use_server_checked_capabilities(self):
        self.assertIn("api('/session/firm','POST'", HTML)
        self.assertIn("Array.isArray(ME.firms)", HTML)
        self.assertIn("ME.can_review_legal", HTML)
        self.assertIn('"can_review_legal": _user_can_review_legal', Path("app.py").read_text(encoding="utf-8"))

    def test_focus_and_small_screen_rules_exist(self):
        self.assertIn(":focus-visible", HTML)
        self.assertIn("@media(max-width:420px)", HTML)
        self.assertIn("@media(forced-colors:active)", HTML)

    def test_primary_navigation_uses_a_nav_landmark(self):
        self.assertIn("h('nav',{className:'primary-nav'", HTML)

    def test_mobile_controls_and_body_copy_meet_readability_targets(self):
        self.assertIn("min-height:44px", HTML)
        self.assertIn(".mut{color:var(--mut);font-size:14px}", HTML)
        self.assertIn(".stat span{color:var(--mut);font-size:14px}", HTML)
        self.assertIn("overflow-x:auto;overscroll-behavior-inline:contain", HTML)

    def test_signup_tab_is_named_request_an_account(self):
        self.assertIn("textContent:LANG==='ar'?'طلب حساب':'Request an account'", HTML)

    def test_deadline_preview_persists_an_audit_summary_and_draft_warning(self):
        self.assertIn("Draft — not verified by a lawyer", HTML)
        self.assertIn("Calculation steps: ", HTML)
        self.assertIn("(result.steps_ar||[]).join(' | ')", HTML)

    def test_admin_deadline_holiday_editor_is_available(self):
        self.assertIn("api('/deadline-holidays')", HTML)
        self.assertIn("api('/deadline-holidays','PUT'", HTML)
        self.assertIn("ME.role==='admin'", HTML)


    def test_phone_layout_keeps_body_copy_and_tap_targets_readable(self):
        self.assertIn("button{min-height:44px}", HTML)
        self.assertIn(".research-role,.research-sources-title,.research-pin,#main .quick-link span,#main .workspace-list-item .item-meta,.research-controls label,.research-source-actions button,.research-message-actions button,#side .me,#side .me a,.pill{font-size:14px}", HTML)
        self.assertIn("@media(max-width:420px){body{font-size:15px}", HTML)
        self.assertIn(".auth-card form>label{display:block;width:100%", HTML)
        self.assertIn(".auth-card .password-row input{min-width:0;flex:1}", HTML)


    def test_whatsapp_reminder_handoff_uses_explicit_click_and_encoded_wa_me_url(self):
        self.assertIn("const whatsappReminder=(dueDate,kind)=>", HTML)
        self.assertIn("window.prompt(", HTML)
        self.assertIn("https://wa.me/", HTML)
        self.assertIn("encodeURIComponent(message)", HTML)
        self.assertIn("whatsappReminder(s.date,'session')", HTML)
        self.assertIn("whatsappReminder(d.due,'deadline')", HTML)
        self.assertIn("Please confirm the details with the law office.", HTML)

    def test_reminder_preferences_screen_exposes_per_user_schedule_controls(self):
        self.assertIn("api('/reminder-preferences')", HTML)
        self.assertIn("api('/reminder-preferences','PUT',payload)", HTML)
        for key in ("email_enabled", "deadline_7_days", "deadline_3_days",
                    "deadline_1_day", "deadline_day_of", "deadline_overdue",
                    "session_day_of", "task_reminders"):
            self.assertIn("['" + key + "'", HTML)
        self.assertIn("تُطبق هذه الخيارات على حسابك داخل هذا المكتب فقط", HTML)


    def test_deadline_calculation_can_be_saved_with_visible_audit_note(self):
        self.assertIn("const calculationNote=", HTML)
        self.assertIn("const saveCalculated=btn(", HTML)
        self.assertIn("Save calculated deadline to case", HTML)
        self.assertIn("await api('/cases/'+id+'/deadlines','POST'", HTML)
        self.assertIn("Calculation steps", HTML)
        self.assertIn("Warnings", HTML)



    def test_mobile_navigation_hint_typography_and_touch_targets(self):
        self.assertIn("className:'nav-scroll-hint'", HTML)
        self.assertIn("Swipe for more", HTML)
        self.assertIn("#side a[role=button]{min-height:44px}", HTML)
        self.assertIn(".tabs a{min-height:44px", HTML)
        self.assertIn("font-size:14px", HTML)
        self.assertIn("@media(max-width:420px)", HTML)
        self.assertIn("Request an account", HTML)



    def test_subscription_billing_ui_has_trial_transfer_and_operator_review(self):
        self.assertIn("api('/billing')", HTML)
        self.assertIn("api('/billing/subscribe','POST'", HTML)
        self.assertIn("api('/billing/payment-submissions','POST'", HTML)
        self.assertIn("api('/platform/billing/payment-submissions')", HTML)
        self.assertIn("bank_transfer", HTML)
        self.assertIn("instapay", HTML)
        self.assertIn("platformBillingPage", HTML)


    def test_answer_correction_button_and_trust_tier_badges_are_rendered(self):
        self.assertIn("Suggest a correction", HTML)
        self.assertIn("api('/answers/corrections','POST'", HTML)
        self.assertIn("api('/admin/corrections')", HTML)
        self.assertIn("trustTierBadge", HTML)
        self.assertIn("Source-matched, not lawyer-reviewed", HTML)
        self.assertIn("verified:[LANG==='ar'?'مراجع من محامٍ مؤهل':'Lawyer-verified'", HTML)
        self.assertIn("source_matched:[LANG==='ar'?'مطابق للمصدر، غير مُراجع من محامٍ':'Source-matched, not lawyer-reviewed'", HTML)
        self.assertIn("Unreviewed", HTML)
        self.assertIn("Lawyer-verified", HTML)

    def test_case_notes_surface_safe_arabic_drafting_skeletons(self):
        self.assertIn("/draft-skeleton?document_type=", HTML)
        self.assertIn("Generate memo skeleton", HTML)
        self.assertIn("Generate pleading skeleton", HTML)
        self.assertIn("Heading-only templates", HTML)
        self.assertIn("محامٍ", HTML)

    def test_case_invoice_and_finance_screens_use_integer_piasters(self):
        self.assertIn("['invoices',uiText('الفواتير','Invoices')]", HTML)
        self.assertIn("['finance',navLabel('الفواتير والتحصيل','Invoices & Finance'),financePage]", HTML)
        self.assertIn("const toPiasters=value=>", HTML)
        self.assertIn("const toMilli=value=>", HTML)
        self.assertIn("api('/cases/'+id+'/invoices','POST'", HTML)
        self.assertIn("'/invoices/'+item.id+'/issue',loadInvoices", HTML)
        self.assertIn("api('/invoices/'+item.id+'/payments','POST'", HTML)
        self.assertIn("api('/finance/invoices/overview')", HTML)
        self.assertIn("/payments/'+payment.id+'/receipt", HTML)
        self.assertIn("not an Egyptian e-tax invoice", HTML)
        self.assertIn("'/invoices/'+item.id+'/void',loadInvoices", HTML)


    def test_calendar_agenda_count_is_announced(self):
        calendar = HTML[HTML.index("async function calendarPage(){"):HTML.index("const caseRow=")]
        self.assertIn("role:'status','aria-live':'polite',textContent:rows.length", calendar)

    def test_calendar_supports_today_and_type_filters(self):
        calendar = HTML[HTML.index("async function calendarPage()"):HTML.index("const caseRow=")]
        self.assertIn("const kind=h('select'", calendar)
        self.assertIn("new Option(uiText('الجلسات','Hearings'),'session')", calendar)
        self.assertIn("new Option(uiText('المواعيد القانونية','Legal deadlines'),'deadline')", calendar)
        self.assertIn("new Option(uiText('المهام','Tasks'),'task')", calendar)
        self.assertIn("const filtered=()=>", calendar)
        self.assertIn("kind.onchange=matterFilter.onchange=()=>{drawMonth();drawAgenda()}", calendar)
        self.assertIn("const today=btn(uiText('اليوم','Today')", calendar)

    def test_invoice_and_subscription_amounts_share_arabic_piaster_parser(self):
        self.assertIn("const egpToPiasters=raw=>", HTML)
        self.assertIn("const toPiasters=value=>egpToPiasters(value)", HTML)
        self.assertIn("piasters=egpToPiasters(amount.value)", HTML)
        self.assertIn(r".replace(/[٠-٩۰-۹]/g", HTML)
        self.assertIn(".replace(/٫/g,'.').replace(/٬/g,',')", HTML)
        self.assertIn("Check the amount thousands separators", HTML)
        self.assertIn("Number(parts[0])*100", HTML)


    def test_document_review_disclosure_exposes_controlled_expanded_state(self):
        self.assertIn("id:'doc-review-'+id+'-'+d.document_id", HTML)
        self.assertIn("toggle.setAttribute('aria-controls',reviewPanel.id)", HTML)
        self.assertIn("toggle.setAttribute('aria-expanded','false')", HTML)
        self.assertIn("toggle.setAttribute('aria-expanded','true')", HTML)
        self.assertIn("reviewPanel.setAttribute('aria-busy','false');reviewPanel.replaceChildren()", HTML)

    def test_document_review_loading_and_completion_states_are_announced(self):
        self.assertIn("role:'status','aria-live':'polite'", HTML)
        self.assertIn("role:'status','aria-live':'polite',textContent:uiText('جارٍ تحميل المقاطع…','Loading text chunks…')", HTML)
        self.assertIn("Loaded '+chunkCount+' text chunks for review", HTML)
        self.assertIn("تم تحميل '+chunkCount+' مقطعاً للمراجعة", HTML)


    def test_browser_acceptance_installs_and_runs_pinned_axe_wcag_gate(self):
        workflow = (ROOT / ".github" / "workflows" / "browser-e2e.yml").read_text(encoding="utf-8")
        browser_tests = (ROOT / "tests" / "browser" / "test_acceptance.py").read_text(encoding="utf-8")
        self.assertIn("axe-core@4.10.3", workflow)
        self.assertRegex(workflow, r"uses: actions/setup-node@v\d+")
        self.assertIn("axe.min.js", browser_tests)
        self.assertIn("self.page.route(", browser_tests)
        self.assertIn("self.page.add_script_tag(url=\"/__axe__/axe.min.js\")", browser_tests)
        self.assertIn("name=nav_name, exact=True", browser_tests)
        self.assertIn("name=\"المهام\", exact=True", browser_tests)
        self.assertIn("'wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'", browser_tests)
        self.assertIn("test_axe_wcag_accessibility_smoke_arabic_english_and_mobile", browser_tests)
        self.assertIn("((1440, 900), (768, 900), (640, 900), (390, 844), (320, 720))", browser_tests)
        self.assertIn('self.page.set_viewport_size({"width": 390, "height": 844})', browser_tests)
        self.assertIn("Horizontal page overflow at", browser_tests)
        self.assertIn("document.documentElement.scrollWidth <= window.innerWidth + 1", browser_tests)


    def test_dynamic_form_label_siblings_are_programmatically_associated(self):
        self.assertIn("let generatedControlId=0", HTML)
        self.assertIn("label.tagName==='LABEL'&&!label.htmlFor", HTML)
        self.assertIn("/^(INPUT|SELECT|TEXTAREA)$/.test(control.tagName)", HTML)
        self.assertIn("label.htmlFor=control.id", HTML)
        self.assertIn("p.placeholder&&!e.hasAttribute('aria-label')", HTML)


    def test_workspace_filters_and_feedback_selects_have_accessible_names(self):
        for label in (
            "Filter tasks by status",
            "Filter calendar by type",
            "Filter by matter",
            "Filter cases by status",
            "Feedback category",
            "Invited user role",
        ):
            self.assertIn(label, HTML)


    def test_dynamic_casework_billing_and_legal_review_selects_are_named(self):
        for label in (
            "Selected subscription plan",
            "Payment method",
            "Legal version",
            "Review type",
            "Review outcome",
            "Task assignee",
            "Task due date",
            "Hearing date",
            "Deadline calculation rule",
            "Deadline trigger date",
            "Additional days",
            "Team member",
            "Case member role",
        ):
            self.assertIn(label, HTML)


    def test_case_consent_and_document_upload_controls_have_accessible_names(self):
        self.assertIn("Confirm firm authorization to process matter data", HTML)
        self.assertIn("Confirm client consent to process matter data", HTML)
        self.assertIn("Choose a case document in PDF or Word format", HTML)


    def test_ai_brief_and_deadline_async_states_are_announced(self):
        self.assertIn("Preparing a brief from case records...", HTML)
        self.assertIn("role:'status','aria-live':'polite','aria-atomic':'true',textContent:uiText('جارٍ إعداد الملخص", HTML)
        self.assertIn("role:'alert','aria-live':'assertive'", HTML)
        self.assertIn("Brief generation completed", HTML)
        self.assertIn("A preliminary deadline has been calculated", HTML)
        self.assertIn("catch(e){preview.replaceChildren(h('p',{className:'bad',role:'alert'", HTML)
        self.assertIn("role:'status','aria-live':'polite','aria-atomic':'true',textContent:uiText('جارٍ الحساب...','Calculating...')", HTML)


    def test_primary_navigation_inactive_and_hover_colors_keep_dark_sidebar_contrast(self):
        self.assertIn("background:transparent;color:#c9d4e8", HTML)
        self.assertIn("color:#c9d4e8;text-align:start", HTML)
        self.assertIn("background:#243b66;color:#fff", HTML)
        self.assertIn("background:var(--ui-blue-soft);color:var(--ui-blue)", HTML)


    def test_success_pill_text_uses_contrast_safe_green_token(self):
        self.assertIn("--ok:#176b45", HTML)
        self.assertIn("--ok-l:#eaf6ef", HTML)
        self.assertIn("--workspace-success:var(--ok)", HTML)
        self.assertIn("--workspace-success-bg:var(--ok-l)", HTML)
        self.assertIn("color:var(--workspace-success)", HTML)


    def test_native_navigation_keeps_horizontal_mobile_and_forced_color_support(self):
        self.assertIn("#side .primary-nav button { width:auto; min-width:max-content; flex:0 0 auto; white-space:nowrap; }", HTML)
        self.assertIn("#side nav button.on { border: 1px solid Highlight; }", HTML)


    def test_form_controls_have_high_contrast_boundaries_and_focus_rings(self):
        self.assertIn("--ui-control-border:#7a8491", HTML)
        self.assertRegex(CSS, r"input,\s*select,\s*textarea\s*\{\s*border-color:\s*#7E8FA8")
        self.assertRegex(CSS, r":where\(button,\s*input,\s*select,\s*textarea,\s*a,\s*\[tabindex\]\):focus-visible\s*\{\s*outline:\s*2px solid #14284B")
        self.assertIn("outline-offset:2px", HTML)


    def test_browser_suite_checks_native_navigation_space_and_enter(self):
        browser_tests = (ROOT / "tests" / "browser" / "test_acceptance.py").read_text(encoding="utf-8")
        self.assertIn("test_primary_navigation_buttons_support_native_keyboard_activation", browser_tests)
        self.assertIn('self.page.keyboard.press("Space")', browser_tests)
        self.assertIn('self.page.keyboard.press("Enter")', browser_tests)


    def test_live_toast_is_mobile_safe_and_does_not_clip_long_messages(self):
        toast = CSS[CSS.index("#toast{"):CSS.index("\n", CSS.index("#toast{"))]
        self.assertIn("z-index:10000", toast)
        self.assertIn("env(safe-area-inset-bottom,0px)", toast)
        self.assertIn("max-width:min(32rem,calc(100vw - 32px))", toast)
        self.assertIn("white-space:normal", toast)
        self.assertIn("overflow-wrap:anywhere", toast)


    def test_browser_modal_acceptance_checks_focus_wrap_escape_and_return(self):
        browser_tests = (ROOT / "tests" / "browser" / "test_acceptance.py").read_text(encoding="utf-8")
        self.assertIn('self.page.keyboard.press("Tab")', browser_tests)
        self.assertIn('self.page.keyboard.press("Escape")', browser_tests)
        self.assertIn('dialog.locator("input").first.evaluate("(el) => el === document.activeElement")', browser_tests)
        self.assertIn('new_case_opener.evaluate("(el) => el === document.activeElement")', browser_tests)


    def test_css_custom_properties_are_defined_before_use(self):
        defined = set(re.findall(r"--([a-zA-Z0-9_-]+)\s*:", CSS))
        references = re.finditer(r"var\(\s*--([a-zA-Z0-9_-]+)(\s*,|\s*\))", CSS)
        for reference in references:
            name, separator = reference.groups()
            has_fallback = separator.lstrip().startswith(",")
            self.assertTrue(
                name in defined or has_fallback,
                f"Undefined CSS custom property --{name} has no fallback at offset {reference.start()}",
            )


    def test_case_task_session_deadline_and_payment_fields_have_explicit_names(self):
        for label in (
            "New task title",
            "Hearing details",
            "Deadline type",
            "Deadline due date",
            "Deadline notes",
            "Payment amount in EGP",
            "Transfer reference (optional)",
            "Fee due date",
        ):
            self.assertIn(label, HTML)


    def test_select_date_and_file_controls_do_not_use_unnamed_constructors(self):
        self.assertNotIn("h('select',{})", HTML)
        self.assertNotIn("h('input',{type:'date'})", HTML)
        self.assertIn("type:'file',accept:'.csv,text/csv','aria-label'", HTML)
        self.assertIn("type:'file',accept:'.pdf,.docx','aria-label'", HTML)


    def test_modal_dialogs_inert_background_and_restore_it_on_close(self):
        self.assertIn("const shell=$('shell');if(shell)shell.inert=true;A.append(overlay)", HTML)
        self.assertIn("if(shell&&!document.querySelector('.modal-backdrop'))shell.inert=false", HTML)
        self.assertIn("overlay.remove()", HTML)


    def test_new_case_validation_error_is_associated_and_clears_on_input(self):
        self.assertIn("id:'new-case-title-error',className:'bad',role:'alert',hidden:true", HTML)
        self.assertIn("k==='title'?titleError:null", HTML)
        self.assertIn("inputs.title.setAttribute('aria-describedby',titleError.id)", HTML)
        self.assertIn("inputs.title.addEventListener('invalid'", HTML)
        self.assertIn("inputs.title.setAttribute('aria-invalid','true')", HTML)
        self.assertIn("inputs.title.removeAttribute('aria-invalid');titleError.hidden=true", HTML)


    def test_modal_accessible_names_reference_visible_headings(self):
        self.assertIn("'aria-labelledby':'new-case-title'", HTML)
        self.assertIn("id:'new-case-title'", HTML)
        self.assertIn("'aria-labelledby':'client-profile-title'", HTML)
        self.assertIn("id:'client-profile-title'", HTML)

    def test_browser_modal_checks_required_title_error_and_recovery(self):
        browser_tests = (ROOT / "tests" / "browser" / "test_acceptance.py").read_text(encoding="utf-8")
        self.assertIn('title_field.get_attribute("aria-invalid")', browser_tests)
        self.assertIn('title_field.get_attribute("aria-describedby")', browser_tests)
        self.assertIn('dialog.get_by_role("alert").is_visible()', browser_tests)
        self.assertIn('title_field.fill("Synthetic accessibility case")', browser_tests)


    def test_login_validation_errors_are_associated_and_announced(self):
        self.assertIn("id:'login-form-error',className:'bad',role:'alert',hidden:true", HTML)
        self.assertIn("e.setAttribute('aria-describedby',loginError.id);p.setAttribute('aria-describedby',loginError.id)", HTML)
        self.assertIn("field.addEventListener('invalid'", HTML)
        self.assertIn("e.setAttribute('aria-invalid','true')", HTML)
        self.assertIn("p.setAttribute('aria-invalid','true')", HTML)
        self.assertIn("loginError.hidden=false", HTML)


    def test_browser_login_validation_error_and_recovery_are_exercised(self):
        browser_tests = (ROOT / "tests" / "browser" / "test_acceptance.py").read_text(encoding="utf-8")
        self.assertIn("test_login_form_exposes_and_clears_associated_validation_errors", browser_tests)
        self.assertIn('email.get_attribute("aria-describedby")', browser_tests)
        self.assertIn('password.get_attribute("aria-invalid")', browser_tests)
        self.assertIn('email.fill("synthetic@example.test")', browser_tests)


    def test_login_validation_alert_hidden_attribute_is_not_overridden_by_inline_display(self):
        self.assertIn("role:'alert',hidden:true", HTML)
        self.assertNotIn("role:'alert',hidden:true,style:'display:block'", HTML)
        self.assertIn("loginError.hidden=true", HTML)


    def test_case_title_validation_alert_uses_associated_hidden_state(self):
        self.assertIn("inputs.title.setAttribute('aria-describedby',titleError.id)", HTML)
        self.assertIn("inputs.title.addEventListener('invalid'", HTML)
        self.assertIn("titleError.hidden=false", HTML)
        self.assertIn("titleError.hidden=true", HTML)
        self.assertNotIn("id:'new-case-title-error',className:'bad',role:'alert',hidden:true,style:'display:block'", HTML)


    def test_dashboard_exposes_active_matter_shortlist_and_respects_accessible_case_list(self):
        self.assertIn("className:'card workspace-active-cases'", HTML)
        self.assertIn("active.slice(0,5).map(c=>listItem", HTML)
        self.assertIn("()=>view(c.id)", HTML)
        self.assertIn("active.length", HTML)

    def test_legal_research_uses_three_pane_source_inspector_without_changing_evidence_contract(self):
        self.assertIn("className:'research-inspector card'", HTML)
        self.assertIn("role:'region',tabIndex:0,'aria-label':LANG==='ar'?'فحص المصدر':'Source inspector'", HTML)
        self.assertIn("grid-template-columns:minmax(205px,235px) minmax(0,1fr) minmax(260px,310px)", HTML)
        self.assertIn("id:'research-source-inspector'", HTML)
        self.assertIn("id:'research-history-pane'", HTML)
        self.assertIn("'aria-controls':'research-history-pane'", HTML)
        self.assertIn("sidebar.classList.toggle('history-collapsed')", HTML)
        self.assertIn(".research-list.history-collapsed>:not(.research-list-head){display:none!important}", HTML)
        self.assertIn("'aria-controls':'research-source-inspector'", HTML)
        self.assertIn("'aria-expanded':'false'", HTML)
        self.assertIn("trigger.setAttribute('aria-expanded','true')", HTML)
        self.assertIn("returnTo.setAttribute('aria-expanded','false')", HTML)
        self.assertIn("className:'g research-inspect-action'", HTML)
        self.assertIn("onclick:e=>inspectSource(s,status,pin,p,e.currentTarget)", HTML)
        self.assertIn("source.text|| (LANG==='ar'?'لم يُرجع نص لهذا السجل من المصدر.':'No passage text was returned for this source record.')", HTML)
        self.assertIn("review_evidence", HTML)
        self.assertIn("const latestByType=Object.create(null)", HTML)
        self.assertIn("const latestReviews=Object.values(latestByType)", HTML)
        self.assertIn("const resetInspector=(returnFocus=false)=>", HTML)
        self.assertIn("sourceInspector.__focusReturn=trigger||document.activeElement", HTML)
        self.assertIn("onclick:()=>resetInspector(true)", HTML)
        self.assertIn("onkeydown:e=>{if(e.key==='Escape'&&sourceInspector.__focusReturn)", HTML)
        self.assertIn("sourceInspector.focus({preventScroll:true})", HTML)
        self.assertIn("@media(max-width:1120px)", HTML)
        self.assertIn("@media(max-width:800px)", HTML)
        self.assertIn(".research-layout>.research-list{max-height:210px;overflow:auto}", HTML)
        self.assertIn(".research-layout>.research-inspector{max-height:380px;overflow:auto}", HTML)
        self.assertIn("@media(prefers-reduced-motion:reduce){#main .quick-link{transition:none}#main .quick-link:hover{transform:none}}", HTML)


    def test_language_switch_preserves_first_run_and_setup_health_views(self):
        self.assertIn("else if(PAGE==='setup')firstRunPage();else if(PAGE==='setup-health')setupHealthPage();", HTML)


    def test_inspecting_a_second_source_closes_the_previous_expanded_control(self):
        self.assertIn("const previousTrigger=sourceInspector.__focusReturn", HTML)
        self.assertIn("previousTrigger!==trigger&&previousTrigger.isConnected", HTML)
        self.assertIn("previousTrigger.setAttribute('aria-expanded','false')", HTML)


    def test_source_inspector_preserves_document_page_and_confidence_provenance(self):
        self.assertIn("p.original_document_name||p.document_name||source.original_document_name||source.document_name||source.file_name", HTML)
        self.assertIn("const pageLocation=[source.page_number,source.page,p.page_number,p.page]", HTML)
        self.assertIn("source.text_location||p.text_location||source.location||p.location", HTML)
        self.assertIn("source.confidence??p.confidence", HTML)
        self.assertIn("(typeof confidence==='number'||typeof confidence==='string')&&confidence!==''", HTML)
        self.assertIn("Original document: ", HTML)
        self.assertIn("Page: ", HTML)
        self.assertIn("Recorded confidence: ", HTML)


    def test_subscription_lock_routes_admins_to_billing_and_informs_members(self):
        self.assertIn("if(ME.role==='admin')billingPage().catch(()=>{});else toast(LANG==='ar'?'المكتب في وضع القراءة فقط؛ تواصل مع مسؤول المكتب.':'This firm is in read-only mode; contact your firm administrator.')", HTML)
        self.assertIn("!p.startsWith('/account/mfa/')", HTML)



    def test_mobile_body_text_and_login_layout_remain_legible_at_phone_width(self):
        self.assertIn("@media(max-width:420px){body{font-size:15px}", HTML)
        self.assertIn(".auth-card{width:calc(100% - 20px);margin:4vh auto;padding:16px}", HTML)
        self.assertIn(".auth-card .password-row{display:flex;width:100%;min-width:0;align-items:stretch}", HTML)
        self.assertIn(".auth-card .password-row input{min-width:0;flex:1}", HTML)
        self.assertIn(".auth-card .password-row button{min-height:44px;flex:0 0 auto}", HTML)


    def test_document_intelligence_workspace_is_matter_scoped_and_bounded(self):
        self.assertIn("function documentIntelligencePanel(caseId,documents)", HTML)
        self.assertIn("api('/cases/'+caseId+'/docs/'+doc.document_id+'/chunks')", HTML)
        self.assertIn("for(const doc of docs.slice(0,40))", HTML)
        self.assertIn("if(totalChars+text.length>1000000)", HTML)
        self.assertIn("data.intelligence.classification", HTML)
        self.assertIn("item.intelligence.candidates", HTML)
        self.assertIn("server_document_intelligence_unavailable", HTML)
        self.assertIn("openDocumentWorkspace=makeBtn", HTML)
        self.assertIn("documentWorkspace.replaceChildren(documentIntelligencePanel", HTML)
        self.assertIn("const needle=normalize(query.value.trim())", HTML)

    def test_document_intelligence_candidates_keep_provenance_and_unverified_status(self):
        self.assertIn("item.intelligence.candidates", HTML)
        self.assertIn("candidate.chunk_ref", HTML)
        self.assertIn("candidate.page", HTML)
        self.assertIn("Candidate output was capped", HTML)
        self.assertNotIn("const extractCandidates=", HTML)
        self.assertNotIn("const classify=(filename,text)=>", HTML)
        self.assertIn("No deadlines are created automatically.", HTML)
        self.assertIn("No text differences were reported between the two versions.", HTML)

    def test_cross_document_comparison_uses_authorized_provenance_api_and_literal_hunks(self):
        panel = HTML[HTML.index("function documentIntelligencePanel(caseId,documents)"):HTML.index("async function view(id)")]
        self.assertIn("api('/documents/compare?'+params.toString())", panel)
        self.assertIn("before_document_id", panel)
        self.assertIn("after_document_id", panel)
        self.assertIn("result.before?.sources", panel)
        self.assertIn("result.after?.sources", panel)
        self.assertIn("Requires lawyer review", panel)
        self.assertIn("Literal text difference; requires lawyer review.", panel)
        self.assertIn("String(change.before||", panel)
        self.assertIn("String(change.after||", panel)

    def test_structured_entity_event_and_relationship_candidates_render_with_provenance(self):
        panel = HTML[HTML.index("function documentIntelligencePanel(caseId,documents)"):HTML.index("async function view(id)")]
        self.assertIn("item.intelligence.structured", panel)
        self.assertIn("allStructured.entities", panel)
        self.assertIn("allStructured.events", panel)
        self.assertIn("allStructured.relationships", panel)
        self.assertIn("record.page", panel)
        self.assertIn("record.chunk_ref", panel)
        self.assertIn("dates and parties only when they appear in the same sentence", panel)
        self.assertIn("No explicit relationship candidates were found.", panel)

    def test_matter_wide_timeline_uses_server_provenance_and_review_warnings(self):
        panel = HTML[HTML.index("function documentIntelligencePanel(caseId,documents)"):HTML.index("async function view(id)")]
        self.assertIn("api('/cases/'+caseId+'/documents/timeline')", panel)
        self.assertIn("result.dated_mentions", panel)
        self.assertIn("result.unparsed_mentions", panel)
        self.assertIn("result.event_candidates", panel)
        self.assertIn("item.chunk_ref", panel)
        self.assertIn("result.warning", panel)
        self.assertIn("No date or event mentions were found in accessible documents.", panel)

    def test_matter_entity_mention_index_displays_exact_match_groups_and_warnings(self):
        panel = HTML[HTML.index("function documentIntelligencePanel(caseId,documents)"):HTML.index("async function view(id)")]
        self.assertIn("api('/cases/'+caseId+'/documents/entity-mentions')", panel)
        self.assertIn("group.matched_values", panel)
        self.assertIn("group.members", panel)
        self.assertIn("Possible repeated mention", panel)
        self.assertIn("result.warning", panel)
        self.assertIn("No exact repeated party or reference mentions were found across multiple documents.", panel)

    def test_event_review_cards_display_exact_date_and_party_source_offsets(self):
        panel = HTML[HTML.index("function documentIntelligencePanel(caseId,documents)"):HTML.index("async function view(id)")]
        self.assertIn("item.date_evidence", panel)
        self.assertIn("item.party_evidence", panel)
        self.assertIn("Date source offsets", panel)
        self.assertIn("Party source offsets", panel)

    def test_local_date_parser_supports_arabic_and_english_named_months(self):
        panel = HTML[HTML.index("const parseDate=value=>{"):HTML.index("const loadedText=id=>")]
        self.assertIn("namedDay", panel)
        self.assertIn("namedFirst", panel)
        self.assertIn("'مارس':3", panel)
        self.assertIn("march:3", panel)
        self.assertIn("yearText.length!==4", panel)

    def test_hijri_timeline_mentions_are_labelled_unconverted(self):
        panel = HTML[HTML.index("function documentIntelligencePanel(caseId,documents)"):HTML.index("async function view(id)")]
        self.assertIn("item.calendar_system==='hijri'", panel)
        self.assertIn("Hijri date not converted", panel)

    def test_amount_candidate_ui_displays_numeric_value_and_currency_uncertainty(self):
        panel = HTML[HTML.index("function documentIntelligencePanel(caseId,documents)"):HTML.index("async function view(id)")]
        self.assertIn("item.amount_numeric", panel)
        self.assertIn("item.currency_code", panel)
        self.assertIn("ambiguous_currency_label", panel)
        self.assertIn("currency unresolved", panel)

    def test_document_classification_edits_are_persisted_with_audit_and_version_checks(self):
        self.assertIn("draftOverrides", HTML)
        self.assertIn("Save classification", HTML)
        self.assertIn("classification','PUT'", HTML)
        self.assertIn("expected_version:persisted?persisted.version:0", HTML)
        self.assertIn("Classification change history", HTML)

    def test_document_original_download_uses_existing_audited_route(self):
        self.assertIn("/cases/'+id+'/docs/'+d.document_id+'/original", HTML)
        self.assertIn("credentials:'same-origin'", HTML)
        self.assertIn("Download original", HTML)

    def test_document_duplicate_signals_are_limited_to_current_matter(self):
        self.assertIn("byte_identical_candidate", HTML)
        self.assertIn("text_identical_extraction_candidate", HTML)
        self.assertIn("Review signals within this matter only", HTML)
        self.assertIn("text equality does not prove original-file identity", HTML)


    def test_research_document_upload_is_matter_scoped_and_explicit(self):
        self.assertIn("accept:'.pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document'", HTML)
        self.assertIn("multiple:true", HTML)
        self.assertIn("const destination=matterSelect.value", HTML)
        self.assertIn("destination!==uploadInput.dataset.destination", HTML)
        self.assertIn("encodeURIComponent(destination)+'/upload'", HTML)
        self.assertIn("uploadSubmit=makeBtn", HTML)
        self.assertIn("uploadSubmit.disabled=!matterSelect.value||!uploadInput.files.length", HTML)
        self.assertIn("item.file.size<=15000000", HTML)
        self.assertIn("credentials:'same-origin'", HTML)
        self.assertIn("X-CSRF-Token", HTML)
        self.assertIn("result.original_file_retained===false", HTML)

    def test_research_upload_warnings_distinguish_ocr_partial_and_failure(self):
        self.assertIn("if(result.ocr_used)", HTML)
        self.assertIn("if(result.ocr_warning)", HTML)
        self.assertIn("OCR was used. Extracted text is unverified", HTML)
        self.assertIn("Only readable pages were indexed", HTML)
        self.assertIn("No readable text could be extracted", HTML)
        self.assertIn(".notice.warning{", HTML)
        self.assertIn(".notice.danger{", HTML)

    def test_research_workspace_uses_coherent_light_palette_and_responsive_upload_layout(self):
        self.assertIn("--workspace-ink:var(--tx)", HTML)
        self.assertIn("--workspace-blue:var(--navy)", HTML)
        self.assertIn("--workspace-success:var(--ok)", HTML)
        self.assertIn("--workspace-warning:#80500b", HTML)
        self.assertIn("--workspace-danger:var(--bad)", HTML)
        self.assertIn("@media(max-width:800px){#main .research-controls{grid-template-columns:minmax(0,1fr)}", HTML)
        self.assertIn(".research-upload-panel{grid-template-columns:minmax(0,1fr)}", HTML)


    def test_application_color_tokens_resolve_to_one_light_palette(self):
        self.assertIn("--navy:#14284b", HTML)
        self.assertIn("--bg:var(--ivory)", HTML)
        self.assertIn("--line:#ded9cc", HTML)
        self.assertIn("--pri:var(--navy)", HTML)
        self.assertIn("--ui-blue:var(--navy)", HTML)
        self.assertIn("--ui-border:var(--line)", HTML)


    def test_legal_source_warning_is_prominent_without_promoting_verification(self):
        self.assertIn("className:'research-source-caution '+(status==='verified_operative_text'?'verified':'warning')", HTML)
        self.assertIn("statusDescriptions[status]||statusDescriptions.outdated_or_under_review", HTML)
        self.assertIn(".research-source-caution.warning{", HTML)
        self.assertIn(".research-source-caution.verified{", HTML)
        self.assertIn(".research-source-caution.verified{background:var(--workspace-success-bg)", HTML)
        self.assertIn("border-inline-start:3px solid var(--workspace-success)", HTML)



    def test_figma_legal_research_refresh_preserves_three_pane_and_upload_workflows(self):
        self.assertIn("--figma-navy:var(--navy)", HTML)
        self.assertIn("#side{background:var(--figma-navy)", HTML)

        def luminance(color):
            channels = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
            linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in channels]
            return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

        def contrast(first, second):
            values = sorted((luminance(first), luminance(second)), reverse=True)
            return (values[0] + 0.05) / (values[1] + 0.05)

        self.assertGreaterEqual(contrast("#202b3a", "#fffefa"), 4.5)
        self.assertGreaterEqual(contrast("#ffffff", "#14284b"), 4.5)
        self.assertGreaterEqual(contrast("#176b45", "#eaf6ef"), 4.5)
        self.assertGreaterEqual(contrast("#a52620", "#fff0ef"), 4.5)
        self.assertIn("#main .research-layout{grid-template-columns:minmax(210px,245px) minmax(0,1fr) minmax(250px,300px)", HTML)
        self.assertIn("#main .research-composer{order:1", HTML)
        self.assertIn("#main .research-thread{order:2", HTML)
        self.assertIn("#main #research-source-inspector", HTML)
        self.assertIn("uploadFiles=async files=>", HTML)
        self.assertIn("const documentWorkspace=h('div',{})", HTML)

    def test_figma_research_refresh_keeps_accessible_responsive_controls(self):
        self.assertIn("@media(max-width:800px){#side{background:var(--figma-navy)", HTML)
        self.assertIn("#main .research-composer button{width:100%}", HTML)
        self.assertIn("@media(prefers-reduced-motion:reduce){#main *", HTML)
        self.assertIn("role:'region',tabIndex:0", HTML)

    def test_document_upload_dropzone_supports_keyboard_and_drag_feedback(self):
        self.assertIn("role:'button',tabIndex:0", HTML)
        self.assertIn("press Enter or Space to choose files", HTML)
        self.assertIn("if(e.key==='Enter'||e.key===' ')", HTML)
        self.assertIn("e.currentTarget.classList.add('is-dragover')", HTML)
        self.assertIn("e.currentTarget.classList.remove('is-dragover')", HTML)
        self.assertIn(".research-upload-dropzone:focus-visible", HTML)

    def test_document_intelligence_exposes_audited_extraction_review_actions(self):
        self.assertIn("const renderChunkReviewCards=()=>{", HTML)
        self.assertIn("renderChunkReviewCards()", HTML)
        self.assertIn("'/cases/'+caseId+'/docs/'+item.doc.document_id+'/chunks/'+chunk.id+'/review'", HTML)
        self.assertIn("outcome:'accepted'", HTML) if "outcome:'accepted'" in HTML else self.assertIn("submitChunkReview(item,chunk,'accepted'", HTML)
        self.assertIn("submitChunkReview(item,chunk,'needs_recheck'", HTML)
        self.assertIn("submitChunkReview(item,chunk,'corrected'", HTML)
        self.assertIn("payload.expected_text_sha256=chunk.text_sha256", HTML)
        self.assertIn("item.chunks=Array.isArray(refreshed.chunks)?refreshed.chunks:[]", HTML)
        self.assertIn("let remaining=100,hasMore=false", HTML)
        self.assertIn("if(remaining<=0){hasMore=true;break}", HTML)
        self.assertIn("latest_review", HTML)

    def test_extraction_review_arabic_copy_is_registered(self):
        catalog = json.loads((ROOT / "static" / "ar-ui-review.json").read_text(encoding="utf-8"))
        self.assertEqual(catalog["entry_count"], len(catalog["entries"]))
        reviewed = {entry["arabic"] for entry in catalog["entries"]}
        self.assertIn("اعتماد النص", reviewed)
        self.assertIn("حفظ التصحيح", reviewed)

    def test_documents_page_is_a_matter_scoped_library_not_a_fabricated_firm_wide_index(self):
        self.assertIn("['documents',navLabel('ذكاء المستندات','Document intelligence'),documentsPage]", HTML)
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("async function law(){")]
        self.assertIn("cases/search?", page)
        self.assertIn("await api('/cases/'+id)", page)
        self.assertIn("documentIntelligencePanel(id,docs)", page)
        self.assertIn("window.DOCUMENT_MATTER_ID=id", page)
        self.assertIn("Upload and index files", page)
        self.assertNotIn("firm-wide document count", page.lower())

    def test_extraction_review_ui_uses_audited_api_and_bounded_history(self):
        self.assertIn("const renderChunkReviewCards=()=>{", HTML)
        self.assertIn("submitChunkReview(item,chunk,'accepted'", HTML)
        self.assertIn("submitChunkReview(item,chunk,'needs_recheck'", HTML)
        self.assertIn("submitChunkReview(item,chunk,'corrected'", HTML)
        self.assertIn("payload.expected_text_sha256=chunk.text_sha256", HTML)
        self.assertIn("'/cases/'+caseId+'/docs/'+item.doc.document_id+'/reviews'", HTML)
        self.assertIn("records.slice(0,100)", HTML)
        self.assertIn("if(records.length>=100)break", HTML)
        self.assertIn("review.reviewed_text", HTML)

    def test_document_library_displays_real_matter_document_metadata(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("async function law(){")]
        self.assertIn("doc.content_type", page)
        self.assertIn("doc.added", page)
        self.assertIn("doc.byte_size", page)
        self.assertIn("doc.extraction_status", page)
        self.assertIn("doc.ocr_used", page)

    def test_document_library_clears_stale_matter_context_when_filter_changes(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("async function law(){")]
        self.assertIn("if(!matterSelect.value){currentDocuments=[];documentRows.replaceChildren();stats.replaceChildren();workspace.replaceChildren();uploadButton.disabled=true;uploadSubmit.disabled=true;summary.textContent=", page)

    def test_document_library_filters_are_driven_by_returned_document_metadata(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("async function law(){")]
        self.assertIn("const renderDocuments=docs=>{", page)
        self.assertIn("new Set(docs.map(doc=>String(doc.extraction_status", page)
        self.assertIn("doc.content_type", page)
        self.assertIn("documentFilter.oninput=()=>{if(!globalMode)renderDocuments(currentDocuments)}", page)
        self.assertIn("documentStatusFilter.onchange=()=>{if(globalMode){globalOffset=0;loadAllAccessibleDocs()}else renderDocuments(currentDocuments)}", page)

    def test_firm_switch_clears_selected_document_matter_context(self):
        self.assertIn("window.DOCUMENT_MATTER_ID=null;window.DOCUMENT_REVIEW_TARGET=null;sessionStorage.me=JSON.stringify(ME)", HTML)

    def test_document_library_metrics_are_derived_from_selected_matter_records(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("async function law(){")]
        self.assertIn("docs.filter(doc=>['text_extracted','complete'].includes(doc.extraction_status)).length", page)
        self.assertIn("docs.filter(doc=>Boolean(doc.ocr_used)).length", page)
        self.assertIn("docs.filter(doc=>doc.ocr_used||!['text_extracted','complete'].includes(doc.extraction_status)||!doc.saved_classification).length", page)
        self.assertIn("Selected matter only", page)
        self.assertIn("Not a document-failure determination", page)

    def test_documents_page_uploads_pdf_and_docx_to_selected_matter(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("async function law(){")]
        self.assertIn("multiple:true", page)
        self.assertIn("accept:'.pdf,.docx,application/pdf", page)
        self.assertIn("item.file.size<=15000000", page)
        self.assertIn("'/cases/'+encodeURIComponent(matterId)+'/upload'", page)
        self.assertIn("credentials:'same-origin'", page)
        self.assertIn("'X-CSRF-Token':decodeURIComponent(csrf)", page)
        self.assertIn("if(succeeded)await loadMatter()", page)
        self.assertIn("role:'button',tabIndex:0", page)
        self.assertIn("is-dragover", page)

    def test_document_library_matter_picker_uses_bounded_server_pagination(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("async function law(){")]
        self.assertIn("const matterLimit=50", page)
        self.assertIn("limit:String(matterLimit)", page)
        self.assertIn("offset:String(matterOffset)", page)
        self.assertIn("matterTotal", page)
        self.assertIn("nextMatter.disabled=matterOffset+matterLimit>=matterTotal", page)

    def test_document_upload_handles_expired_sessions_and_read_only_firms(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("async function law(){")]
        self.assertIn("response.status===401", page)
        self.assertIn("response.status===423", page)
        self.assertIn("This firm is read-only; contact your firm administrator.", page)

    def test_document_library_filters_saved_classification_state(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("async function law(){")]
        self.assertIn("documentClassificationFilter", page)
        self.assertIn("classificationValue==='saved'?!!doc.saved_classification", page)
        self.assertIn("documentClassificationFilter.onchange=()=>{if(globalMode){globalOffset=0;loadAllAccessibleDocs()}else renderDocuments(currentDocuments)}", page)

    def test_workspace_global_search_uses_authorized_bounded_matter_search(self):
        shell = HTML[HTML.index("function shell(title"):HTML.index("\nfunction mfaFirmSwitcher()")]
        self.assertIn("Global search across accessible matters, clients and documents", shell)
        self.assertIn("limit:'8',offset:'0'", shell)
        self.assertIn("api('/cases/search?'+matterParams.toString())", shell)
        self.assertIn("globalSearchInput.onkeydown", shell)
        self.assertIn("globalSearchRequest++;globalSearchButton.disabled=false", shell)
        self.assertIn("view(item.id)", shell)

    def test_document_context_resets_upload_queue_and_filters_between_matters(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("async function law(){")]
        self.assertIn("uploadResults.replaceChildren();uploadStatus.textContent='';uploadInput.value=''", page)
        self.assertIn("documentFilter.value='';documentTypeFilter.value='';documentStatusFilter.value='';documentClassificationFilter.value=''", page)

    def test_sidebar_uses_lexora_brand_identity_from_figma(self):
        self.assertIn("h('h1',{className:'brand-name'", HTML)
        self.assertIn("h('span',{textContent:'Lexora'})", HTML)
        self.assertIn("className:'brand-subtitle'", HTML)
        self.assertIn("#side .brand-name", HTML)

    def test_document_library_supports_pdf_docx_file_type_filter(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("async function law(){")]
        self.assertIn("documentTypeFilter", page)
        self.assertIn("documentTypeFilter.value==='pdf'", page)
        self.assertIn("wordprocessingml", page)
        self.assertIn("documentTypeFilter.onchange=()=>{if(globalMode){globalOffset=0;loadAllAccessibleDocs()}else renderDocuments(currentDocuments)}", page)
        self.assertIn("file_type:documentTypeFilter.value", page)

    def test_document_analysis_loads_classification_alongside_extracted_chunks(self):
        self.assertIn("const [data,classification]=await Promise.all([api('/cases/'+caseId+'/docs/'+doc.document_id+'/chunks'),api('/cases/'+caseId+'/docs/'+doc.document_id+'/classification').catch(()=>null)])", HTML)

    def test_document_library_localizes_extraction_statuses(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("async function law(){")]
        self.assertIn("const statusNames=", page)
        self.assertIn("ocr_unverified", page)
        self.assertIn("partial_text_ocr_unavailable", page)
        self.assertIn("new Option(statusName(value),value)", page)

    def test_document_matter_picker_shows_case_and_client_context(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("async function law(){")]
        self.assertIn("m.case_number", page)
        self.assertIn("m.case_year", page)
        self.assertIn("m.client", page)
        self.assertIn("m.opposing_party", page)

    def test_original_download_handles_expired_session_and_purged_object(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("async function law(){")]
        self.assertIn("const downloadOriginal=async doc=>", page)
        self.assertIn("response.status===404", page)
        self.assertIn("Original file is unavailable or was purged under the retention policy.", page)
        self.assertIn("URL.createObjectURL(blob)", page)

    def test_document_library_filters_saved_categories_and_normalizes_arabic_search(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("\nasync function law(){")]
        self.assertIn("clearDocumentFilters=btn", page)
        self.assertIn("normalizeLibrarySearch", page)
        self.assertIn("replace(/[أإآٱ]/g,'ا')", page)
        self.assertIn("replace(/[٠-٩]/g", page)
        self.assertIn("Object.entries(categoryNames)", page)
        self.assertIn("doc.saved_classification===classificationValue", page)

    def test_language_switch_preserves_documents_workspace(self):
        self.assertIn("if(PAGE==='documents')documentsPage();else if(window.CASE_ID)", HTML)

    def test_document_filter_row_has_room_for_reset_action_and_stacks_on_mobile(self):
        self.assertIn("repeat(3,minmax(130px,180px)) auto", HTML)
        self.assertIn("@media(max-width:700px){#main .document-library-filter>.row{grid-template-columns:minmax(0,1fr)}}", HTML)

    def test_accessible_documents_global_view_uses_permission_filtered_api_and_paging(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("\nasync function law(){")]
        self.assertIn("All documents I can access", page)
        self.assertIn("api('/documents/search?'+params.toString())", page)
        self.assertIn("globalOffset", page)
        self.assertIn("doc.case_id", page)
        self.assertIn("Open matter", page)
        self.assertIn("These results cover document metadata only", page)

    def test_global_document_view_applies_selected_tab_filter_to_rows_and_stats(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("\nasync function law(){")]
        self.assertIn("visibleItems=items.filter(doc=>", page)
        self.assertIn("visibleItems.length?visibleItems.map(doc=>", page)
        self.assertIn("readyOnPage=visibleItems.filter(doc=>", page)
        self.assertIn("attentionOnPage=visibleItems.filter(doc=>", page)
        self.assertIn("pageBytes=visibleItems.reduce((total,doc)=>", page)

    def test_global_document_open_matter_adds_paged_case_to_selector(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("\nasync function law(){")]
        self.assertIn("Array.from(matterSelect.options).some(option=>option.value===value)", page)
        self.assertIn("matterSelect.add(new Option", page)
        self.assertIn("list.hidden=true", page)

    def test_cross_matter_text_search_ui_is_bilingual_and_warns_about_unverified_excerpts(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("\nasync function law(){")]
        self.assertIn("api('/documents/search-text?'", page)
        self.assertIn("Search extracted text across accessible matters", page)
        self.assertIn("results are extracted-text matches, not verified facts or legal conclusions", page)
        self.assertIn("item.page", page)
        self.assertIn("item.excerpt", page)

    def test_cross_matter_text_search_results_are_paginated(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("\nasync function law(){")]
        self.assertIn("textSearchOffset", page)
        self.assertIn("textSearchTotal", page)
        self.assertIn("offset:String(textSearchOffset)", page)
        self.assertIn("previousTextSearch", page)
        self.assertIn("nextTextSearch", page)

    def test_document_file_icons_do_not_mislabel_non_docx_files_as_word(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("\nasync function law(){")]
        self.assertIn("endsWith('.docx')?'DOCX':'FILE'", page)

    def test_figma_theme_keeps_destructive_actions_red_and_disabled_states_visible(self):
        self.assertIn("#main button.d{background:var(--bad)", HTML)
        self.assertIn("#main button:disabled{opacity:.55;cursor:not-allowed}", HTML)

    def test_documents_workspace_defaults_to_authorized_library_when_no_matter_is_selected(self):
        page = HTML[HTML.index("async function documentsPage(){"):HTML.index("\nasync function law(){")]
        self.assertIn("await loadMatters();", page)
        self.assertIn("if(!matterSelect.value)await loadAllAccessibleDocs();", page)
        self.assertIn("list.hidden=!list.children.length", page)

    def test_global_document_metric_uses_compact_single_column_layout(self):
        self.assertIn(".document-library-stats.global-document-stats{grid-template-columns:minmax(0,1fr)}", HTML)
        self.assertIn("stats.classList.add('global-document-stats')", HTML)
        self.assertIn("stats.classList.remove('global-document-stats')", HTML)

    def test_legal_research_source_caution_has_explicit_verification_heading(self):
        self.assertIn("Recorded source status: verified operative text", HTML)
        self.assertIn("Source verification warning", HTML)
        self.assertIn("#main .research-source-caution strong{display:block", HTML)

    def test_legal_research_summarizes_source_verification_before_citations(self):
        self.assertIn("const cautionCount=sourceItems.filter", HTML)
        self.assertIn("Source verification required", HTML)
        self.assertIn("of '+sourceItems.length+' sources need verification", HTML)
        self.assertIn("Recorded verification status", HTML)

    def test_multi_file_upload_reports_per_file_progress(self):
        self.assertIn("for(const [index,item] of valid.entries())", HTML)
        self.assertIn("index+1)+' / '+valid.length", HTML)
        self.assertIn("uploadPanel.setAttribute('aria-busy','true')", HTML)
        self.assertIn("uploadPanel.setAttribute('aria-busy','false')", HTML)

    def test_answer_rating_controls_listing_export_and_trust_badges_are_present(self):
        self.assertIn("answer-rating-panel", HTML)
        self.assertIn("Save rating", HTML)
        self.assertIn("/research/answers/'+encodeURIComponent(m.answer_id)+'/rating", HTML)
        self.assertIn("/research/answer-ratings?limit=100&offset=0", HTML)
        self.assertIn("/research/answer-ratings/export.csv", HTML)
        self.assertIn("answerAnalysisPanel.append(trustTierBadge(answerTier||'unreviewed'))", HTML)
        self.assertIn(".answer-rating-panel{", CSS)
        self.assertIn(".research-rating-tools{", CSS)

    def test_pending_document_review_target_is_cleared_at_auth_and_firm_boundaries(self):
        self.assertIn(
            "window.DOCUMENT_MATTER_ID=null;window.DOCUMENT_REVIEW_TARGET=null;login();throw new Error('auth')",
            HTML,
        )
        self.assertGreaterEqual(
            HTML.count(
                "window.DOCUMENT_MATTER_ID=null;window.DOCUMENT_REVIEW_TARGET=null;sessionStorage.me=JSON.stringify(ME)"
            ),
            2,
        )


    def test_calendar_uses_month_grid_with_selectable_days_and_agenda(self):
        calendar_start = HTML.index("async function calendarPage(){")
        calendar_end = HTML.index("const caseRow=", calendar_start)
        page = HTML[calendar_start:calendar_end]
        self.assertIn("calendar-month-grid", page)
        self.assertIn("key===selectedDay", page)
        self.assertIn("drawAgenda()", page)
        self.assertIn("calendar-event-dot", page)
        self.assertIn("/calendar.ics", page)

    def test_sidebar_brand_uses_existing_app_icon_asset(self):
        self.assertIn("src:'/static/app-icon.svg'", HTML)
        self.assertIn("className:'brand-mark'", HTML)

    def test_document_library_uses_responsive_file_card_layout(self):
        self.assertIn("#main .document-library-list{display:grid", HTML)
        self.assertIn("#main .document-library-file-icon{display:grid", HTML)
        self.assertIn("#main .document-library-item:hover", HTML)

    def test_research_scope_explains_verified_corpus_abstention(self):
        self.assertIn("research-scope-guidance", HTML)
        self.assertIn("assistant abstains rather than guessing", HTML)
        self.assertIn("research-status-banner", HTML)

    def test_primary_navigation_groups_existing_routes_without_weakening_role_gates(self):
        nav_start = HTML.index("const allNavItems=")
        definitions_end = HTML.index(";const primaryIds=", nav_start)
        nav_definitions = HTML[nav_start:definitions_end]
        nav_end = HTML.index("A.replaceChildren", definitions_end)
        nav = HTML[nav_start:nav_end]
        self.assertIn("primaryIds=new Set", nav)
        for route in ("dash", "cases", "clients", "law", "documents", "tasks", "calendar", "finance", "feedback", "settings"):
            self.assertIn("['" + route + "'", nav_definitions)
        self.assertIn("ME.role==='admin'", nav_definitions)
        self.assertIn("ME.platform_roles", nav_definitions)
        self.assertIn("ME.can_review_legal", nav_definitions)
        self.assertIn("className:'nav-more'", HTML)
        self.assertIn("window.DOCUMENT_REVIEW_TARGET=null", nav)


        self.assertIn("answer-rating-panel", HTML)


    def test_dashboard_prioritizes_overdue_work_and_keeps_finance_in_navigation(self):
        start = HTML.index("async function dash(){")
        end = HTML.index("\nasync function ", start + 1)
        dashboard = HTML[start:end]
        self.assertIn("dashboard-attention", dashboard)
        self.assertIn("Needs your attention", dashboard)
        self.assertIn("overdueTasks+overdueDeadlines.length", dashboard)
        self.assertIn("Review tasks", dashboard)
        self.assertIn("Open calendar", dashboard)
        self.assertNotIn("Recorded fees", dashboard)
        self.assertNotIn("Outstanding fees", dashboard)
        self.assertNotIn("Quick access", dashboard)
        self.assertIn("['finance'", HTML)
        self.assertIn("financePage", HTML)


    def test_document_filters_use_progressive_disclosure(self):
        start = HTML.index("async function documentsPage(){")
        end = HTML.index("\nasync function ", start + 1)
        page = HTML[start:end]
        self.assertIn("className:'document-primary-filter'", page)
        self.assertIn("className:'document-advanced-filters'", page)
        self.assertIn("h('details'", page)
        self.assertIn("h('summary'", page)
        self.assertIn("documentTypeFilter,documentStatusFilter,documentClassificationFilter,clearDocumentFilters", page)
        self.assertIn("#main .document-advanced-filters[open] summary", HTML)

    def test_upload_queue_announces_each_file_as_a_list_item(self):
        self.assertIn("className:'research-upload-results',role:'list'", HTML)
        self.assertIn("className:'research-upload-item '+item.state,role:'listitem'", HTML)
        self.assertIn("'aria-live':'polite'", HTML)


    def test_matter_workspace_groups_all_tabs_and_keeps_matter_context_visible(self):
        start = HTML.index("async function view(id){")
        end = HTML.index("\n// Bilingual UI:", start)
        page = HTML[start:end]
        for group in ("overview", "work", "records", "finance", "team"):
            self.assertIn("id:'" + group + "'", page)
        for tab in ("sum", "brief", "tasks", "sess", "dead", "docs", "ask", "notes", "fees", "invoices", "team", "log"):
            self.assertIn("['" + tab + "'", page)
        self.assertIn("matter-section-nav", page)
        self.assertIn("matter-subnav", page)
        self.assertIn("aria-pressed", page)
        self.assertIn("aria-current", page)
        self.assertIn("matter-context-strip", page)
        self.assertIn("matter-progress-context", page)
        self.assertIn("window.DOCUMENT_REVIEW_TARGET=null", page)
        self.assertIn("#main .matter-section-nav{flex-wrap:nowrap", HTML)


    def test_matter_document_download_requires_retention_confirmation(self):
        start = HTML.index("async function view(id){")
        end = HTML.index("\n// Bilingual UI:", start)
        page = HTML[start:end]
        self.assertIn("d.original_available===true||d.original_available===1?btn", page)
        self.assertIn("downloadOriginal||originalStatus", page)
        self.assertIn("Original file is unavailable or was purged under the retention policy.", page)

    def test_matter_extraction_review_discloses_ocr_and_partial_page_status(self):
        start = HTML.index("const renderChunkReview=(container,data)=>")
        end = HTML.index("const original=h('textarea'", start)
        page = HTML[start:end]
        self.assertIn("reviewDoc.ocr_used===true||reviewDoc.ocr_used===1", HTML)
        self.assertIn("reviewDoc.extraction_status==='partial_text_ocr_unavailable'", HTML)
        self.assertIn("const extractedPage=chunk.page!==undefined&&chunk.page!==null&&chunk.page!==''?chunk.page:chunk.page_number", HTML)
        self.assertIn("const pageRef=h('input',{value:chunk.latest_review&&chunk.latest_review.page_reference?chunk.latest_review.page_reference:''", HTML)


    def test_matter_ask_explains_verified_corpus_abstention(self):
        start = HTML.index("if(TAB==='ask')")
        end = HTML.index("if(TAB==='log')", start)
        ask = HTML[start:end]
        self.assertIn("research-scope-guidance", ask)
        self.assertIn("assistant abstains rather than guessing", ask)
        self.assertIn("provenance and review requirements", ask)
        self.assertIn("askBox(id)", ask)


    def test_research_new_chat_is_a_draft_and_history_starts_collapsed(self):
        research = HTML[HTML.index("async function law(){"):HTML.index("\nfunction documentIntelligencePanel(")]
        self.assertIn("className:'research-list card'", research)
        self.assertIn("const newChat=async()=>{\n   // Keep a new conversation as a client-side draft until the first message is sent.\n   activeId=null;renderMessages([]);renderList();composer.focus();\n };", research)
        self.assertNotIn("const c=await api('/research/conversations','POST',{});\n   activeId=c.id;renderMessages([])", research)
        self.assertIn("if(!activeId){const c=await api('/research/conversations','POST',{});activeId=c.id}", research)


    def test_research_source_inspector_is_hidden_until_a_citation_is_selected(self):
        research = HTML[HTML.index("async function law(){"):HTML.index("\nfunction documentIntelligencePanel(")]
        self.assertIn("sourceInspector.hidden=true;", research)
        self.assertIn("const resetInspector=(returnFocus=false)=>{sourceInspector.hidden=true;", research)
        self.assertIn("const inspectSource=(source,status,pin,provenance,trigger)=>{\n  sourceInspector.hidden=false;", research)
        self.assertIn("#main .research-layout:has(.research-inspector:not([hidden]))", HTML)


    def test_legal_research_scope_uses_accessible_segmented_controls_and_conditional_matter_picker(self):
        research = HTML[HTML.index("async function law(){"):HTML.index("\nfunction documentIntelligencePanel(")]
        self.assertIn("className:'research-scope-tabs',role:'group'", research)
        self.assertIn("['verified_corpus',LANG==='ar'?'القانون المصري المتحقق':'Verified Egyptian law']", research)
        self.assertIn("['firm_documents',LANG==='ar'?'بحث القضية':'Case research']", research)
        self.assertIn("['office',uiText('مستندات المكتب','Office documents')]", research)
        self.assertIn("'aria-pressed':String(value===scopeSelect.value)", research)
        self.assertIn("matterLabel.hidden=scopeSelect.value!=='firm_documents'", research)
        self.assertIn("scopeSelect.hidden=true", research)
        self.assertIn('"arabic": "القانون المتحقق"', (ROOT / "static" / "ar-ui-review.json").read_text(encoding="utf-8"))


    def test_legal_research_starts_with_question_composer_examples_and_text_only_empty_state(self):
        research = HTML[HTML.index("async function law(){"):HTML.index("\nfunction documentIntelligencePanel(")]
        message_renderer = research[research.index("const renderMessages="):research.index("const loadConversation=")]
        self.assertIn("className:'research-example-chips'", research)
        self.assertIn("researchEmptyState.hidden=messages.length>0;researchExamples.hidden=messages.length>0", message_renderer)
        self.assertIn("className:'research-empty-state'", research)
        self.assertIn("className:'research-composer-heading'", research)
        self.assertIn("className:'research-assistance-label'", research)
        self.assertIn("className:'research-main'},researchStatus,composerArea,thread", research)
        self.assertNotIn("className:'research-empty'", message_renderer)
        self.assertNotIn("btn(uiText('محادثة جديدة','New conversation'),()=>newChat(),'g')", message_renderer)


    def test_legal_research_help_is_progressive_and_upload_uses_compact_matter_gated_paperclip(self):
        research = HTML[HTML.index("async function law(){"):HTML.index("\nfunction documentIntelligencePanel(")]
        self.assertIn("className:'research-help-details'", research)
        self.assertIn("textContent:LANG==='ar'?'اعرف المزيد':'Learn more'", research)
        self.assertIn("uploadPanel.hidden=true", research)
        self.assertIn("const paperclipButton=makeBtn('📎'", research)
        self.assertIn("paperclipButton.disabled=value!=='firm_documents'||!matterSelect.value", research)
        self.assertIn("paperclipButton.disabled=scopeSelect.value!=='firm_documents'||!matterSelect.value", research)
        self.assertIn("composer,paperclipButton,send,uploadPanel", research)
        self.assertIn(".research-upload-panel .research-upload-dropzone{display:none!important}", HTML)
        self.assertIn('"arabic": "اعرف المزيد"', (ROOT / "static" / "ar-ui-review.json").read_text(encoding="utf-8"))


    def test_legal_research_rating_choices_overflow_menu_and_page_search_visibility(self):
        research = HTML[HTML.index("async function law(){"):HTML.index("\nfunction documentIntelligencePanel(")]
        self.assertIn("className:'answer-rating-choices',role:'group'", research)
        self.assertIn("['correct',LANG==='ar'?'صحيحة':'Correct']", research)
        self.assertIn("['partially_correct',LANG==='ar'?'جزئي':'Partial']", research)
        self.assertIn("['wrong',LANG==='ar'?'خاطئة':'Wrong']", research)
        self.assertIn("overall.value=value", research)
        self.assertIn("className:'research-rating-menu'", research)
        self.assertIn("className:'research-rating-menu-items'", research)
        self.assertIn("PAGE==='law')return", HTML)
        self.assertIn(".research-list-head>b{white-space:nowrap", HTML)
        self.assertIn('"arabic": "أدوات التقييم"', (ROOT / "static" / "ar-ui-review.json").read_text(encoding="utf-8"))


    def test_legal_research_corpus_count_uses_reviewer_endpoint_and_source_matched_status_is_explicit(self):
        research = HTML[HTML.index("async function law(){"):HTML.index("\nfunction documentIntelligencePanel(")]
        self.assertIn("if(!ME.can_review_legal)", research)
        self.assertIn("api('/legal-review/coverage')", research)
        self.assertIn("row.documents_with_verified_operational_text", research)
        self.assertIn("researchCorpusStatus", research)
        self.assertIn("No verified legal texts are available yet. Try Case research or Office documents.", research)
        self.assertIn("message.trust_tier||(message.result&&message.result.trust_tier))==='source_matched'", research)
        self.assertIn("Test mode: Source-matched — not lawyer-reviewed", research)


    def test_legal_research_new_conversation_is_bilingual_and_upload_tooltip_matches_disabled_reason(self):
        research = HTML[HTML.index("async function law(){"):HTML.index("\nfunction documentIntelligencePanel(")]
        self.assertIn("makeBtn(LANG==='ar'?'محادثة جديدة':'New conversation',newChat,'primary')", research)
        self.assertIn("Choose Firm documents first", research)
        self.assertIn("paperclipButton.title=value!=='firm_documents'", research)
        self.assertIn("paperclipButton.title=scopeSelect.value!=='firm_documents'", research)
        self.assertIn('"arabic": "اختر مستندات المكتب أولاً"', (ROOT / "static" / "ar-ui-review.json").read_text(encoding="utf-8"))


    def test_research_rating_overflow_menu_uses_valid_class_selectors(self):
        self.assertIn(".research-rating-menu summary{", HTML)
        self.assertIn(".research-rating-menu summary::-webkit-details-marker{", HTML)
        self.assertIn(".research-rating-menu-items{", HTML)
        self.assertNotIn("..research-rating-menu", HTML)
        self.assertNotIn(". .research-rating-menu", HTML)


    def test_research_upload_panel_spans_the_composer_grid(self):
        self.assertIn(".research-upload-panel{grid-column:1/-1;grid-template-columns:minmax(0,1fr);", HTML)


    def test_research_example_questions_remain_compact_at_mobile_width(self):
        self.assertIn("@media(max-width:800px){#main .research-example-chip{width:auto;max-width:100%;flex:0 1 auto}}", HTML)


    def test_research_composer_keeps_input_paperclip_and_send_on_one_mobile_row(self):
        self.assertIn("@media(max-width:800px){#main .research-composer{grid-template-columns:minmax(0,1fr) auto auto}#main .research-composer button{width:auto}#main .research-composer>.mut{grid-column:1/-1}}", HTML)


    def test_firm_document_workspace_and_open_action_are_hidden_outside_firm_documents_scope(self):
        research = HTML[HTML.index("async function law(){"):HTML.index("\nfunction documentIntelligencePanel(")]
        self.assertIn("openDocumentWorkspace.hidden=value!=='firm_documents'", research)
        self.assertIn("openDocumentWorkspace.hidden=scopeSelect.value!=='firm_documents'", research)
        self.assertIn("documentWorkspace.hidden=true", research)
        self.assertIn("documentWorkspace.hidden=false", research)
        self.assertIn("if(value!=='firm_documents'){documentWorkspace.replaceChildren();documentWorkspace.hidden=true;uploadPanel.hidden=true", research)


    def test_research_upload_disclosure_exposes_and_resets_accessible_state(self):
        research = HTML[HTML.index("async function law(){"):HTML.index("\nfunction documentIntelligencePanel(")]
        self.assertIn("id:'research-upload-panel'", research)
        self.assertIn("paperclipButton.setAttribute('aria-controls','research-upload-panel')", research)
        self.assertIn("paperclipButton.setAttribute('aria-expanded','false')", research)
        self.assertIn("paperclipButton.setAttribute('aria-expanded',String(expanded))", research)
        self.assertIn("uploadPanel.hidden=!expanded", research)
        self.assertIn("uploadPanel.hidden=true;paperclipButton.setAttribute('aria-expanded','false')", research)

    def test_research_upload_results_use_list_semantics_and_preserve_assertive_errors(self):
        research = HTML[HTML.index("async function law(){"):HTML.index("\nfunction documentIntelligencePanel(")]
        self.assertIn("className:'research-upload-results',role:'list','aria-live':'polite','aria-relevant':'additions text','aria-atomic':'false'", research)
        self.assertIn("className:'research-upload-item '+item.state,role:'listitem'", research)
        self.assertIn("uploadWarnings=h('div',{className:'research-upload-warnings'})", research)
        self.assertIn("role:kind==='error'?'alert':'status'", research)
    def test_password_change_custom_validation_marks_and_clears_invalid_fields(self):
        settings = HTML[HTML.index("async function settingsPage"):HTML.index("\nasync function feedbackPage")]
        self.assertIn("confirmPassword.setAttribute('aria-invalid','true')", settings)
        self.assertIn("confirmPassword.setAttribute('aria-describedby','toast')", settings)
        self.assertIn("confirmPassword.focus()", settings)
        self.assertIn("newPassword.setAttribute('aria-invalid','true')", settings)
        self.assertIn("newPassword.setAttribute('aria-describedby','toast')", settings)
        self.assertIn("newPassword.focus()", settings)
        self.assertIn("const clearPasswordError=field=>{field.removeAttribute('aria-invalid');field.removeAttribute('aria-describedby')}", settings)
        self.assertIn("if(newPassword.value===confirmPassword.value)clearPasswordError(confirmPassword)", settings)
        self.assertIn("currentPassword.addEventListener('input',()=>{if(newPassword.value!==currentPassword.value)clearPasswordError(newPassword)})", settings)

    def test_case_summary_includes_chronological_timeline_for_supported_records(self):
        summary = HTML[HTML.index("if(TAB==='sum'){"):HTML.index("if(TAB==='brief'){")]
        helper = HTML[HTML.index("function caseTimelineEvents(c){"):HTML.index("\nfunction openPage(")]
        self.assertIn("caseTimelineEvents(c)", summary)
        self.assertIn("className:'case-timeline-list',role:'list'", summary)
        self.assertIn("role:'listitem'", summary)
        self.assertIn("event.kind==='hearing'", summary)
        self.assertIn("event.kind==='deadline'", summary)
        self.assertIn("event.kind==='task'", summary)
        self.assertIn("c.sessions", helper)
        self.assertIn("c.deadlines", helper)
        self.assertIn("c.tasks", helper)
        self.assertIn("sort((a,b)=>a.date.localeCompare(b.date))", helper)
        self.assertIn("No dated hearings, legal deadlines or tasks yet.", summary)

    def test_legal_research_default_scope_persists_per_firm_and_user_without_persisting_matter_ids(self):
        research = HTML[HTML.index("async function law(){"):HTML.index("\nfunction documentIntelligencePanel(")]
        self.assertIn("lc_research_scope_default_", research)
        self.assertIn("String(ME.firm_id||'0')+'_'+String(ME.id||'0')", research)
        self.assertIn("localStorage.getItem(researchScopePreferenceKey)", research)
        self.assertIn("['verified_corpus','firm_documents','office','metadata_only'].includes(savedScope)", research)
        self.assertIn("localStorage.setItem(researchScopePreferenceKey,scopeSelect.value)", research)
        self.assertIn("scopeSelect.value=value;scopeSelect.dispatchEvent(new Event('change'))", research)
        self.assertIn("scopeSelect.onchange=()=>{persistResearchScope();", research)
        self.assertNotIn("localStorage.setItem(researchScopePreferenceKey,matterSelect.value)", research)

    def test_case_list_distinguishes_first_run_empty_state_from_filtered_no_matches(self):
        cases = HTML[HTML.index("async function casesPage(){"):HTML.index("\nasync function corpusCoverage(){")]
        self.assertIn("const noCasesYet=total===0&&!appliedQuery&&!appliedStatus", cases)
        self.assertIn("empty(uiText('لا توجد قضايا بعد.','No matters yet.'),uiText('+ قضية جديدة','+ New case'),newCase)", cases)
        self.assertIn("empty(uiText('لا توجد قضايا مطابقة.','No matching cases.'))", cases)
        self.assertIn("box.replaceChildren(summary,...(rows.length?rows.map(caseRow):[emptyState]))", cases)

    def test_client_list_first_run_empty_state_respects_permissions_and_load_errors(self):
        clients = HTML[HTML.index("async function clients(initialQuery='')"):HTML.index("\nasync function casesPage(){")]
        self.assertIn("const noProfilesYet=!needle&&!profilesError&&!profiles.length", clients)
        self.assertIn("ME.role==='admin'?uiText('+ ملف عميل جديد','+ New client profile'):null", clients)
        self.assertIn("ME.role==='admin'?()=>clientProfileForm():null", clients)
        self.assertIn("const emptyState=profilesError?null:noProfilesYet", clients)
        self.assertIn("emptyState?[h('div',{className:'card'},emptyState)]:[]", clients)

    def test_global_search_has_a_single_registered_keyboard_shortcut(self):
        shell = HTML[HTML.index("function shell(title"):HTML.index("\nasync function dash()")]
        self.assertIn("'aria-keyshortcuts':'Control+K Meta+K'", shell)
        self.assertIn("window.__lcGlobalSearchShortcutInstalled", shell)
        self.assertIn("(event.ctrlKey||event.metaKey)", shell)
        self.assertIn("event.key.toLowerCase()!=='k'", shell)
        self.assertIn("target?.isContentEditable||['INPUT','TEXTAREA','SELECT'].includes(target?.tagName)", shell)
        self.assertIn("input.focus();input.select()", shell)
        self.assertIn("PAGE==='law'", shell)

    def test_active_firm_context_is_visible_even_for_single_firm_users(self):
        shell = HTML[HTML.index("function shell(title"):HTML.index("\nasync function dash()")]
        self.assertIn("const activeFirm=firmOptions.find(f=>Number(f.firm_id)===Number(ME.firm_id))||(firmOptions.length===1?firmOptions[0]:null)", shell)
        self.assertIn("className:'tenant-context',role:'note'", shell)
        self.assertIn("textContent:activeFirm.firm_name", shell)
        self.assertIn(")),tenantContext,firmSwitch,", shell)

    def test_active_firm_context_displays_localized_membership_role(self):
        shell = HTML[HTML.index("function shell(title"):HTML.index("\nasync function dash()")]
        self.assertIn("admin:'مسؤول المكتب',lawyer:'محامٍ'", HTML)
        self.assertIn("const activeRole=activeFirm&&(activeFirm.role||ME.role)", shell)
        self.assertIn("textContent:permissionName(activeRole)", shell)
        self.assertIn("textContent:activeFirm.firm_name", shell)

    def test_casework_required_fields_use_shared_accessible_validation(self):
        self.assertIn("const markFieldInvalid=field=>{field.setAttribute('aria-invalid','true');field.setAttribute('aria-describedby','toast');field.focus()}", HTML)
        self.assertIn("const clearFieldInvalid=field=>{field.removeAttribute('aria-invalid');field.removeAttribute('aria-describedby')}", HTML)
        self.assertIn("const watchFieldValidity=field=>{const clear=()=>{if(field.checkValidity()&&String(field.value||'').trim())clearFieldInvalid(field)}", HTML)
        casework = HTML[HTML.index("if(TAB==='tasks')"):HTML.index("if(TAB==='docs')")]
        self.assertIn("watchFieldValidity(tt)", casework)
        for field in ("tt","sd","ruleSelect","trigger","title","due","holidayDate","holidayName","txt"):
            self.assertIn("markFieldInvalid("+field+")", casework)
        self.assertIn("watchFieldValidity(sd)", casework)
        self.assertIn("[title,due,trigger,ruleSelect].forEach(watchFieldValidity)", casework)
        self.assertIn("watchFieldValidity(holidayDate);watchFieldValidity(holidayName)", casework)
        self.assertIn("watchFieldValidity(txt)", casework)
        self.assertIn("[title,amount,paid].forEach(watchFieldValidity)", casework)
        self.assertIn("watchFieldValidity(line.description)", casework)
        self.assertIn("try{toMilli(line.quantity.value);clearFieldInvalid(line.quantity)}catch(_){}})", casework)
        self.assertIn("try{toPiasters(line.price.value);clearFieldInvalid(line.price)}catch(_){}})", casework)
        self.assertIn("markFieldInvalid(line.quantity)", casework)
        self.assertIn("markFieldInvalid(line.price)", casework)
        self.assertIn("markFieldInvalid(line.description)", casework)
        self.assertIn("requiredFields.filter(field=>!String(field.value||'').trim()||!field.checkValidity()).forEach(markFieldInvalid)", casework)

    def test_display_density_preference_persists_per_firm_and_user_and_preserves_targets(self):
        self.assertIn("function applyDensityPreference()", HTML)
        self.assertIn("lc_density_'+String(ME.firm_id||'0')+'_'+String(ME.id||'0')", HTML)
        self.assertIn("localStorage.setItem(densityPreferenceKey,value)", HTML)
        self.assertIn("['compact','comfortable'].includes(savedDensity)", HTML)
        self.assertIn(':root[data-density="compact"] .card{padding:10px;margin-bottom:10px}', HTML)
        self.assertIn(':root[data-density="compact"] button,:root[data-density="compact"] input,:root[data-density="compact"] select{padding:6px 10px;min-height:44px}', HTML)
        self.assertIn("uiText('تفضيلات العرض','Display preferences')", HTML)

    def test_reduced_motion_preference_persists_per_firm_and_user_and_overrides_system(self):
        self.assertIn("function applyMotionPreference()", HTML)
        self.assertIn("lc_motion_'+String(ME.firm_id||'0')+'_'+String(ME.id||'0')", HTML)
        self.assertIn("document.documentElement.dataset.motion=saved==='reduce'?'reduce':'system'", HTML)
        self.assertIn("localStorage.setItem(motionPreferenceKey,value)", HTML)
        self.assertIn(':root[data-motion="reduce"] *,:root[data-motion="reduce"] *::before,:root[data-motion="reduce"] *::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}', HTML)
        self.assertIn("@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}", HTML)
        self.assertIn("uiText('تفضيلات إمكانية الوصول','Accessibility preferences')", HTML)

    def test_dashboard_exposes_a_direct_document_analysis_action(self):
        dashboard = HTML[HTML.index("function dash()"):HTML.index("\nasync function tasksPage(")]
        self.assertIn("btn(uiText('تحليل مستند','Analyze a document'),()=>openPage('documents',documentsPage),'g')", dashboard)
        self.assertIn("workspace-actions", dashboard)
        self.assertIn("openPage('law',law)", dashboard)

    def test_document_library_empty_matter_state_offers_upload_only_when_allowed(self):
        renderer = HTML[HTML.index("const renderDocuments=docs=>"):HTML.index("\n documentFilter.oninput")]
        self.assertIn("const noDocumentsYet=docs.length===0&&!globalMode&&Number(matterSelect.value)>0&&!uploadButton.disabled", renderer)
        self.assertIn("empty(uiText('لا توجد مستندات','No documents'),uiText('اختيار ملفات','Choose files'),()=>uploadButton.click())", renderer)
        self.assertIn("No documents match these filters.", renderer)
        self.assertIn("docs.length===0?empty(uiText('لا توجد مستندات','No documents'))", renderer)
        self.assertIn("!globalMode", renderer)
        self.assertIn("!uploadButton.disabled", renderer)

    def test_global_search_includes_permission_scoped_client_results(self):
        shell = HTML[HTML.index("function shell(title"):HTML.index("\nasync function dash()")]
        clients = HTML[HTML.index("async function clients(initialQuery='')"):HTML.index("\nasync function casesPage()")]
        self.assertIn("api('/cases/search?'+matterParams.toString())", shell)
        self.assertIn("api('/clients/search?'+clientParams.toString())", shell)
        self.assertIn("openPage('clients',()=>clients(item.name||q))", shell)
        self.assertIn("if(initialQuery)search.value=String(initialQuery).slice(0,200)", clients)
        self.assertIn("Global search across accessible matters, clients and documents", shell)
        self.assertIn("workspace-search-group", shell)

    def test_global_search_includes_permission_scoped_document_results(self):
        shell = HTML[HTML.index("function shell(title"):HTML.index("\nasync function dash()")]
        self.assertIn("api('/documents/search?'+documentParams.toString())", shell)
        self.assertIn("documentsFound=documentResult.status==='fulfilled'&&Array.isArray(documentResult.value.items)?documentResult.value.items:[]", shell)
        self.assertIn("window.DOCUMENT_MATTER_ID=Number(item.case_id)", shell)
        self.assertIn("libraryPage(item.case_id,null,{...item,legacy:true})", shell)
        self.assertIn("api('/documents/library?mode=metadata&'+documentParams.toString())", shell)
        self.assertIn("libraryPage(file.case_id,null,file)", shell)
        self.assertIn("Global search across accessible matters, clients and documents", shell)
        self.assertIn("workspace-search-group", shell)

    def test_conflict_check_short_query_has_inline_accessible_error_and_recovers(self):
        start = HTML.index("async function clients(initialQuery='')")
        clients = HTML[start:HTML.index("\nasync function ", start + 10)]
        self.assertIn("id:'conflict-check-query'", clients)
        self.assertIn("id:'conflict-check-query-error',className:'notice danger',role:'alert',hidden:true", clients)
        self.assertIn("cq.setAttribute('aria-invalid','true')", clients)
        self.assertIn("cq.setAttribute('aria-describedby','conflict-check-query-error')", clients)
        self.assertIn("cq.focus()", clients)
        self.assertIn("cqError.hidden=false", clients)
        self.assertIn("cq.oninput=()=>{if(cq.value.trim().length>=2)", clients)
        self.assertIn("cqError.hidden=true", clients)

    def test_legal_review_pass_requires_accessible_evidence_url_error_and_recovers(self):
        start = HTML.index("async function reviewWorkbench()")
        review = HTML[start:HTML.index("\nasync function ", start + 10)]
        self.assertIn("id:'legal-review-evidence-url',type:'url'", review)
        self.assertIn("id:'legal-review-evidence-error',className:'notice danger',role:'alert',hidden:true", review)
        self.assertIn("evidence.setAttribute('aria-invalid','true')", review)
        self.assertIn("evidence.setAttribute('aria-describedby','legal-review-evidence-error')", review)
        self.assertIn("evidence.focus()", review)
        self.assertIn("evidenceError.hidden=false", review)
        self.assertIn("evidence.oninput=()=>{if(evidence.value.trim())", review)
        self.assertIn("outcome.onchange=()=>{if(outcome.value!=='pass')", review)
        self.assertIn("evidenceError.hidden=true", review)

    def test_ai_brief_requires_accessible_firm_and_client_consent(self):
        start = HTML.index("if(TAB==='brief'){")
        brief = HTML[start:HTML.index("if(TAB==='tasks')", start)]
        self.assertIn("id:'brief-consent-error',className:'notice danger',role:'alert',hidden:true", brief)
        self.assertIn("field.setAttribute('aria-invalid','true')", brief)
        self.assertIn("field.setAttribute('aria-describedby','brief-consent-error')", brief)
        self.assertIn("(!firmConsent.checked?firmConsent:clientConsent).focus()", brief)
        self.assertIn("firmConsent.onchange=()=>{if(firmConsent.checked&&clientConsent.checked)clearConsentError()}", brief)
        self.assertIn("clientConsent.onchange=()=>{if(firmConsent.checked&&clientConsent.checked)clearConsentError()}", brief)
        self.assertIn("consentError,run,result)", brief)

    def test_legal_review_requires_accessible_version_selection(self):
        start = HTML.index("async function reviewWorkbench()")
        review = HTML[start:HTML.index("\nasync function ", start + 10)]
        self.assertIn("id:'legal-review-version'", review)
        self.assertIn("id:'legal-review-version-error',className:'notice danger',role:'alert',hidden:true", review)
        self.assertIn("chosen.setAttribute('aria-invalid','true')", review)
        self.assertIn("chosen.setAttribute('aria-describedby','legal-review-version-error')", review)
        self.assertIn("chosen.focus()", review)
        self.assertIn("if(!chosen.value){showVersionError();return}", review)
        self.assertIn("chosen.onchange=()=>{clearVersionError();", review)
        self.assertIn("chosen.removeAttribute('aria-invalid')", review)

    def test_research_document_workspace_and_save_to_matter_share_accessible_matter_validation(self):
        start = HTML.index("async function law(){")
        research = HTML[start:HTML.index("\nfunction documentIntelligencePanel(", start)]
        self.assertIn("const showResearchMatterError=()=>{matterSelect.setAttribute('aria-invalid','true')", research)
        self.assertIn("if(!matterSelect.value){showResearchMatterError();return}", research)
        self.assertIn("Save to matter", research)
        self.assertIn("destination.reportValidity()", research)
        self.assertIn("if(!await currentTurn(message))return", research)
        self.assertIn("matterSelect.removeAttribute('aria-invalid')", research)
        self.assertIn("matterSelectError.hidden=true", research)

    def test_research_answer_rating_validation_is_inline_accessible_and_recovers(self):
        start = HTML.index("const ratingChoices=h('div'", HTML.index("async function law(){"))
        rating = HTML[start:HTML.index("ratingPanel.append", start)]
        self.assertIn("id:'answer-rating-error',className:'notice danger',role:'alert',hidden:true", rating)
        self.assertIn("field.setAttribute('aria-invalid','true')", rating)
        self.assertIn("field.setAttribute('aria-describedby','answer-rating-error')", rating)
        self.assertIn("missing.focus()", rating)
        self.assertIn("expected.focus()", rating)
        self.assertIn("overall.onchange=()=>clearRatingError(overall)", rating)
        self.assertIn("citationAccuracy.onchange=()=>clearRatingError(citationAccuracy)", rating)
        self.assertIn("expected.oninput=()=>clearRatingError(expected)", rating)

    def test_global_search_command_palette_filters_permission_scoped_navigation(self):
        start = HTML.index("const allNavItems=")
        navigation = HTML[start:HTML.index("function mfaFirmSwitcher()", start)]
        search_start = HTML.index("async function runGlobalSearch()")
        search = HTML[search_start:start]
        self.assertIn("const renderCommandPalette=query=>", navigation)
        self.assertIn("commandItems.filter(([id,label])", navigation)
        self.assertIn("role:'list'", navigation)
        self.assertIn("role:'listitem'", navigation)
        self.assertIn("globalSearchInput.oninput=()=>{globalSearchRequest++;globalSearchButton.disabled=false", navigation)
        self.assertIn("globalSearchInput.onkeydown=e=>{const value=globalSearchInput.value.trim()", navigation)
        self.assertIn("if(q.startsWith('>')){renderCommandPalette(q.slice(1));return}", search)
        self.assertIn("globalSearchInput.placeholder=uiText(", navigation)

    def test_global_search_command_palette_supports_arrow_navigation_and_escape(self):
        results = HTML[HTML.index("const globalSearchResults=h('div'" ):HTML.index("const globalSearchButton=", HTML.index("const globalSearchResults=h('div'"))]
        navigation = HTML[HTML.index("const allNavItems="):HTML.index("function mfaFirmSwitcher()", HTML.index("const allNavItems="))]
        self.assertIn("globalSearchResults.addEventListener('keydown',event=>", results)
        self.assertIn("event.key==='ArrowDown'||event.key==='ArrowUp'", results)
        self.assertIn("buttons[(index+direction+buttons.length)%buttons.length]?.focus()", results)
        self.assertIn("event.key==='Escape'", results)
        self.assertIn("globalSearchInput.focus()", results)
        self.assertIn("value.startsWith('>')&&e.key==='ArrowDown'", navigation)

    def test_global_search_command_palette_includes_create_actions_with_role_gating(self):
        start = HTML.index("const allNavItems=")
        navigation = HTML[start:HTML.index("function mfaFirmSwitcher()", start)]
        self.assertIn("const commandItems=[...allNavItems,['new-case'", navigation)
        self.assertIn("()=>newCase()", navigation)
        self.assertIn("...(ME.role==='admin'?[['new-client'", navigation)
        self.assertIn("()=>clientProfileForm()", navigation)
        self.assertIn("const runCommand=item=>", navigation)
        self.assertIn("commandItems.filter(([id,label])", navigation)
        self.assertIn("commandItems.find(([id,label])", navigation)

    def test_feedback_category_selector_has_visible_associated_label(self):
        feedback_form = HTML[HTML.index("async function feedbackPage()"):HTML.index("\nconst whatsappReminder=")]
        self.assertIn("const categoryField=h('label'", feedback_form)
        self.assertIn("textContent:ar?'فئة الملاحظة':'Feedback category'", feedback_form)
        self.assertIn("}},categoryField,titleField,messageField,submit);", feedback_form)

    def test_client_profile_phone_field_uses_native_telephone_semantics(self):
        profile_form = HTML[HTML.index("async function clientProfileForm("):HTML.index("\nasync function clients(initialQuery='')")]
        self.assertIn("type:key==='email'?'email':key==='phone'?'tel':undefined", profile_form)
        self.assertIn("autocomplete:key==='email'?'email':key==='phone'?'tel':undefined", profile_form)
        self.assertIn("inputmode:key==='phone'?'tel':undefined", profile_form)

    def test_case_list_search_uses_native_search_input_semantics(self):
        cases_page = HTML[HTML.index("async function casesPage()"):HTML.index("\nasync function corpusCoverage()")]
        self.assertIn("const q=h('input',{type:'search'", cases_page)
        self.assertIn("Search title, client, case number or opposing party", cases_page)

    def test_frontend_deadline_and_reminder_dates_use_cairo_calendar_day(self):
        self.assertIn("timeZone:'Africa/Cairo'", HTML)
        self.assertIn("function cairoDateKey(date=new Date(),dayOffset=0)", HTML)
        self.assertIn("today=cairoDateKey()", HTML)
        self.assertEqual(HTML.count("requested_as_of:cairoDateKey()"), 2)
        reminder = HTML[HTML.index("function localReminderToday()"):HTML.index("function sendLocalReminderSummary(")]
        self.assertIn("function localReminderToday(){return cairoDateKey()}", reminder)
        self.assertIn("tomorrow=cairoDateKey(new Date(),1)", HTML)
        calendar = HTML[HTML.index("async function calendarPage(){"):HTML.index("const caseRow=")]
        self.assertIn("const todayKey=cairoDateKey(),todayDate=new Date(todayKey+'T00:00:00')", calendar)

    def test_document_intelligence_upload_prevents_duplicate_submissions_and_refreshes(self):
        start = HTML.index("async function view(id)")
        docs_start = HTML.index("if(TAB==='docs')", start)
        docs_end = HTML.index("\n if(window.DOCUMENT_REVIEW_TARGET", docs_start)
        upload = HTML[docs_start:docs_end]
        self.assertIn("(()=>{let uploadBusy=false;return btn(", upload)
        self.assertIn("if(!f.files[0]||uploadBusy)return", upload)
        self.assertIn("uploadBusy=true", upload)
        self.assertIn("finally{uploadBusy=false}", upload)
        self.assertIn("await again()", upload)
        self.assertNotIn("const uploadIndexButton=", upload)

    def test_task_and_calendar_completion_actions_prevent_duplicate_requests(self):
        helper_start = HTML.index("const actionButton=")
        helper_end = HTML.index("function applyMotionPreference()", helper_start)
        helper = HTML[helper_start:helper_end]
        self.assertIn("if(busy)return", helper)
        self.assertIn("control.disabled=true", helper)
        self.assertIn("finally{busy=false;control.disabled=false;control.removeAttribute('aria-busy');control.textContent=label}", helper)
        tasks = HTML[HTML.index("async function tasksPage"):HTML.index("async function calendarPage")]
        calendar = HTML[HTML.index("async function calendarPage"):HTML.index("async function casesPage")]
        self.assertIn("actionButton(uiText('إنجاز المهمة','Complete task'),'/tasks/'+t.id+'/done',tasksPage)", tasks)
        self.assertIn("actionButton(uiText('إنجاز','Complete'),'/tasks/'+x.id+'/done',calendarPage)", calendar)
        self.assertIn("actionButton(uiText('إنجاز','Complete'),'/deadlines/'+x.id+'/done',calendarPage)", calendar)


    def test_invoice_issue_and_void_controls_share_duplicate_request_guard(self):
        helper_start = HTML.index("const actionButton=")
        helper_end = HTML.index("function applyMotionPreference()", helper_start)
        helper = HTML[helper_start:helper_end]
        self.assertIn("const payload=prepare?prepare():undefined", helper)
        self.assertIn("if(payload===false)return", helper)
        self.assertIn("if(busy)return", helper)
        self.assertIn("finally{busy=false;control.disabled=false;control.removeAttribute('aria-busy');control.textContent=label}", helper)
        invoices_start = HTML.index("const renderInvoices=")
        invoices_end = HTML.index("async function loadInvoices", invoices_start)
        invoices = HTML[invoices_start:invoices_end]
        self.assertIn("actionButton(uiText('إصدار الفاتورة','Issue invoice')", invoices)
        self.assertIn("'/invoices/'+item.id+'/issue',loadInvoices", invoices)
        self.assertIn("actionButton(uiText('إلغاء الفاتورة','Void invoice')", invoices)
        self.assertIn("'/invoices/'+item.id+'/void',loadInvoices", invoices)


    def test_invoice_payment_ui_reuses_idempotency_key_for_ambiguous_retry(self):
        invoices_start = HTML.index("const renderInvoices=")
        invoices_end = HTML.index("async function loadInvoices", invoices_start)
        invoices = HTML[invoices_start:invoices_end]
        self.assertIn("let paymentBusy=false,paymentKey=null,paymentFingerprint=null,paymentButton", invoices)
        self.assertIn("if(paymentBusy)return", invoices)
        self.assertIn("paymentButton.disabled=true", invoices)
        self.assertIn("const fingerprint=JSON.stringify(payload)", invoices)
        self.assertIn("if(!paymentKey||paymentFingerprint!==fingerprint)", invoices)
        self.assertIn("idempotency_key:paymentKey", invoices)
        self.assertIn("paymentKey=null;paymentFingerprint=null", invoices)
        self.assertIn("finally{paymentBusy=false;paymentButton.disabled=false}", invoices)

    def test_global_search_keeps_successful_sections_when_another_section_fails(self):
        search_start = HTML.index("async function runGlobalSearch()")
        search_end = HTML.index("globalSearchInput.oninput", search_start)
        search = HTML[search_start:search_end]
        self.assertIn("await Promise.allSettled([", search)
        self.assertIn("matterResult.status==='fulfilled'", search)
        self.assertIn("clientResult.status==='fulfilled'", search)
        self.assertIn("documentResult.status==='fulfilled'", search)
        self.assertIn("filter(result=>result.status==='rejected').length", search)
        self.assertIn("Some search sections are temporarily unavailable; the results shown are partial.", search)
        self.assertIn("Search is temporarily unavailable. Check your connection and try again.", search)
        self.assertNotIn("await Promise.all([", search)
        self.assertIn("let globalSearchRequest=0", HTML)
        self.assertIn("const requestId=++globalSearchRequest", search)
        self.assertIn("if(requestId!==globalSearchRequest)return", search)
        self.assertIn("if(requestId===globalSearchRequest)globalSearchButton.disabled=false", search)
        self.assertIn("globalSearchRequest++;globalSearchButton.disabled=false", HTML)
        effective_handler_start = HTML.rindex("globalSearchInput.oninput=")
        effective_handler_end = HTML.index("globalSearchInput.onkeydown", effective_handler_start)
        effective_handler = HTML[effective_handler_start:effective_handler_end]
        self.assertIn("globalSearchRequest++;globalSearchButton.disabled=false", effective_handler)
        self.assertIn("renderCommandPalette(value.slice(1))", effective_handler)


    def test_calendar_view_switch_exposes_its_group_label(self):
        start = HTML.index("const monthMode=btn")
        end = HTML.index("const monthNav=", start)
        view_switch = HTML[start:end]
        self.assertIn("role:'group'", view_switch)
        self.assertIn("'aria-label':uiText('طريقة عرض التقويم','Calendar view')", view_switch)
        self.assertIn("aria-pressed','true'", view_switch)
        self.assertIn("aria-pressed','false'", view_switch)


    def test_named_calendar_and_matter_navigation_groups_have_group_semantics(self):
        self.assertIn("className:'calendar-month-grid',role:'group','aria-label':uiText('التقويم الشهري','Monthly calendar')", HTML)
        self.assertIn("className:'matter-section-nav',role:'group','aria-label':uiText('أقسام ملف القضية','Matter sections')", HTML)
        self.assertIn("className:'matter-subnav',role:'group','aria-label':uiText('صفحات القسم الحالي','Pages in current section')", HTML)


    def test_login_password_visibility_button_controls_password_field(self):
        login_start = HTML.index("function login(mode='signin')")
        login_end = HTML.index("\nfunction ", login_start + 10)
        login = HTML[login_start:login_end]
        self.assertIn("p.id='login-password'", login)
        self.assertIn("'aria-controls':'login-password'", login)
        self.assertIn("p.type=p.type==='password'?'text':'password'", login)


    def test_shared_action_button_announces_pending_state_and_restores_label(self):
        helper_start = HTML.index("const actionButton=")
        helper_end = HTML.index("function applyMotionPreference()", helper_start)
        helper = HTML[helper_start:helper_end]
        self.assertIn("control.setAttribute('aria-busy','true')", helper)
        self.assertIn("control.textContent=uiText('جار التنفيذ…','Working…')", helper)
        self.assertIn("control.removeAttribute('aria-busy')", helper)
        self.assertIn("control.textContent=label", helper)

    def test_mobile_data_tables_can_scroll_without_forcing_page_width(self):
        self.assertIn("@media(max-width:800px){#main table{display:block;max-width:100%;overflow-x:auto", HTML)
        self.assertIn("#main table th,#main table td{white-space:normal;overflow-wrap:anywhere;min-width:72px}", HTML)
        self.assertIn("#main table caption{white-space:normal;text-align:start}", HTML)

if __name__ == "__main__":
    unittest.main()
