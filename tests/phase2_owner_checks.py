"""Interactive desktop acceptance checks using a temporary fictional office."""
from io import BytesIO
from queue import Queue
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import os
from docx import Document
from playwright.sync_api import sync_playwright
from phase2_review import initialize, launch, seed, email, password, phrase, output


def review(page, url, lang):
    ar = lang == 'ar'
    def t(en, arabic):
        return arabic if ar else en
    def go(name):
        page.locator(f'#side [data-page="{name}"]').click()
        page.wait_for_selector(f'#main[data-page="{name}"]')
    def click(label):
        page.get_by_role('button',name=label,exact=True).first.click()
    def shot(name):
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
        page.screenshot(path=output/f'{name}-{lang}.png',full_page=True)
    errors=[]
    page.set_default_timeout(5000)
    page.on('dialog',lambda dialog:dialog.accept())
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto(url)
    if not ar:
        page.locator('[data-lang-switch]').first.click()
    page.fill('input[type=email]',email)
    page.fill('#login-password',password)
    page.click('button[type=submit]')
    page.wait_for_selector('#side')
    if not ar:
        seed(page,url)
    if os.getenv('FOCUS_ACCESS'):
        case_id=next(c['id'] for c in page.request.get(url+'cases').json() if c['title']=='Lease review')
    else:
        shot('overview')
        assert page.locator('.workspace-topbar').is_hidden()
        page.locator('.search-launch').click()
        assert page.locator('.workspace-global-search input').is_visible()
        page.locator('.search-launch').click()
        if not os.getenv('FOCUS_SCHEDULE'):
            go('cases')
            page.get_by_text('Lease review',exact=True).first.click()
            page.wait_for_selector('.case-strip')
            assert page.locator('.case-strip').count()==1 and not page.locator('.case-facts input').count()
            shot('case')
            click(t('Edit case','تعديل القضية'))
            if ar:
                click('إلغاء')
            else:
                page.get_by_label('Court',exact=True).fill('Example Court')
                click('Save changes')
                page.locator('dd').filter(has_text='Example Court').wait_for()
            page.locator('.case-strip').get_by_text(t('Documents','المستندات'),exact=True).click()
            click(t('+ Upload document','+ رفع مستند'))
            client=page.get_by_label(t('Client','العميل'),exact=True)
            dest=page.get_by_label(t('Destination','الوجهة'),exact=True)
            assert client.is_disabled() and 'Atlas Example' in client.locator('option:checked').inner_text()
            assert dest.is_disabled() and 'Lease review' in dest.locator('option:checked').inner_text()
            shot('case-upload')
            doc=Document()
            doc.add_paragraph('Fictional preselected case attachment')
            buf=BytesIO()
            doc.save(buf)
            name='Preselected-'+lang+'.docx'
            page.locator('input[type=file]:visible').first.set_input_files(dict(name=name,
                mimeType='application/vnd.openxmlformats-officedocument.wordprocessingml.document',buffer=buf.getvalue()))
            with page.expect_response(lambda r:'/documents/library/upload?' in r.url) as saved:
                click(t('Save','حفظ'))
            assert saved.value.ok
            click(name)
            assert 'Fictional preselected' in page.locator('.doc-body').inner_text()
            print(lang,'case and preselected upload passed',flush=True)
        go('calendar')
        display=page.get_by_label(t('View','طريقة العرض'),exact=True)
        assert not page.locator('.schedule-options input[type=date]:visible').count()
        page.get_by_label(t('Period','الفترة'),exact=True).select_option('custom')
        assert page.locator('.schedule-options input[type=date]:visible').count()==2
        display.select_option('calendar')
        page.wait_for_selector('.office-month')
        assert display.locator('option').count()==3
        assert page.locator('.view-select').bounding_box()['width'] < 180
        for kind in ('hearing','task'):
            if kind=='task':
                click(t('Tasks','المهام'))
            day=page.locator('[data-day][aria-current=date]')
            day.locator('.day-add').click()
            page.get_by_label(t('Case','القضية'),exact=True).last.select_option(index=1)
            if kind=='task':
                page.get_by_label(t('Task','المهمة'),exact=True).fill('Fixture task '+lang)
            with page.expect_response(lambda r:r.request.method=='POST' and r.url.endswith(('/tasks','/sessions'))) as saved:
                click(t('Save','حفظ'))
            assert saved.value.ok
            day.locator('.event-chip').first.wait_for()
            day.locator('.day-select').click()
            page.locator('.day-summary>button').first.wait_for()
            assert page.locator('.office-month').evaluate("""g=>[...g.querySelectorAll('section')].every(c=>
              [...c.children].every(b=>b.getBoundingClientRect().right<=c.getBoundingClientRect().right+1 &&
              b.getBoundingClientRect().left>=c.getBoundingClientRect().left-1))""")
            shot('calendar-'+kind)
        page.set_viewport_size(dict(width=390,height=844))
        assert page.locator('.month-scroll').evaluate('el=>el.scrollWidth<=el.clientWidth+1')
        assert not day.locator(".event-chip:visible").count()
        day.locator('.day-select').click()
        page.screenshot(path=output/f'phone-calendar-{lang}.png')
        page.locator('.compact-day-add').click()
        assert page.get_by_label(t('Date','التاريخ'),exact=True).last.input_value()==day.get_attribute('data-day')
        click(t('Cancel','إلغاء'))
        page.set_viewport_size(dict(width=1440,height=940))
        display.select_option('agenda')
        page.wait_for_selector('.office-agenda')
        shot('agenda')
        print(lang,'schedule passed',flush=True)
        if os.getenv('FOCUS_SCHEDULE'):
            assert not errors,errors
            return
        go('library')
        for ext in (['docx','pdf'] if not ar else ['docx']):
            click(t('+ Upload document','+ رفع مستند'))
            client=page.get_by_label(t('Client','العميل'),exact=True)
            assert page.get_by_label(t('Destination','الوجهة'),exact=True).is_hidden()
            client.select_option(label='Atlas Example')
            dest=page.get_by_label(t('Destination','الوجهة'),exact=True)
            assert dest.locator('option').count()==2 and 'Lease review' in dest.inner_text()
            dest.select_option(index=1)
            case_id=int(dest.input_value())
            marker='Fictional exhibit '+lang+' '+ext
            if ext=='docx':
                doc=Document()
                doc.add_paragraph(marker)
                buf=BytesIO()
                doc.save(buf)
                data=buf.getvalue()
                mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            else:
                sheet=page.context.browser.new_page()
                sheet.set_content('<p>'+marker+'</p>')
                data=sheet.pdf()
                sheet.close()
                mime='application/pdf'
            original_name=('Document-'+('x'*205)+'.docx') if ext=='docx' and not ar else f'Example-{lang}.{ext}'
            name=original_name[:195]+'.docx' if len(original_name)>200 else original_name
            page.locator('input[type=file]').first.set_input_files(dict(name=original_name,mimeType=mime,buffer=data))
            shot('upload-'+ext)
            with page.expect_response(lambda r:'/documents/library/upload?' in r.url) as upload:
                click(t('Save','حفظ'))
            assert upload.value.ok
            click(name)
            page.locator('.doc-body').wait_for()
            assert marker in page.inner_text('.doc-body')
            original=page.locator('a[href$="/original"]').first.get_attribute('href')
            assert page.request.get(url.rstrip('/')+original).body()==data
            assert page.request.get(url.rstrip('/')+original.removesuffix('/original')).json()['case_id']==case_id
            with page.expect_popup() as preview:
                page.locator('a[href$="/original/preview"]').first.click()
            preview.value.wait_for_load_state('domcontentloaded')
            if ext=='docx':
                assert marker in preview.value.inner_text('body')
            else:
                assert page.request.get(url.rstrip('/')+original+'/preview').body()==data
            if ext=='pdf':
                preview.value.wait_for_timeout(1800)
            preview.value.screenshot(path=output/f'preview-{ext}-{lang}.png')
            preview.value.close()
            click(t('Close preview','إغلاق المعاينة'))
            print(lang,ext,'passed',flush=True)
    go('access')
    click(t('+ Add user','+ إضافة مستخدم'))
    form=page.locator('.local-account')
    form.locator('input').first.fill('Local '+lang)
    address=lang+'@example.test'
    form.locator('input[type=email]').fill(address)
    form.locator('select').select_option('lawyer')
    shot('local')
    for field in form.locator('input[type=password]').all():
        field.fill(password)
    with page.expect_response(lambda r:r.url.endswith('/users') and r.request.method=='POST') as created:
        click(t('Create account','إنشاء الحساب'))
    assert created.value.ok,(created.value.status,created.value.text()[:120])
    page.wait_for_selector('.permission-grid')
    assert not page.locator('.permission-grid input:checked').count()
    shot('permissions')
    guest=page.context.browser.new_page()
    guest.set_default_timeout(5000)
    guest.goto(url)
    guest.fill('input[type=email]',address)
    guest.fill('#login-password',password)
    guest.click('button[type=submit]')
    guest.wait_for_selector('#side')
    assert not guest.locator('#side [data-page=access]').count()
    assert guest.request.get(url+'cases').status in (403,404)
    if not ar:
        page.get_by_placeholder('Client or matter name').fill('Lease')
        click('Find matters')
        with page.expect_response(lambda r:r.url.endswith('/members') and r.request.method=='POST') as added:
            click('Assign now')
        assert added.value.ok
        page.get_by_role('button',name='Assign now').wait_for(state='detached')
        page.get_by_label('Scope',exact=True).select_option('assigned')
        page.locator('input[name="cases.view"]').check()
        with page.expect_response(lambda r:'/admin/access/' in r.url and r.request.method=='PUT') as changed:
            click('Preview and save')
        assert changed.value.ok
        visible=guest.request.get(url+'cases')
        assert visible.ok and [c['title'] for c in visible.json()]==['Lease review'],(visible.status,visible.text()[:140])
        print('Grant restricted to assigned case passed',flush=True)
    guest.close()
    print(lang,'local user passed',flush=True)
    csrf=next(c['value'] for c in page.context.cookies() if c['name']=='lc_csrf')
    def post(path,**data):
        response=page.request.post(url+path,data=data,headers={'X-CSRF-Token':csrf})
        assert response.ok,(path,response.status)
        return response.json()
    post(f'cases/{case_id}/docs',name='Exhibit.txt',text='Fictional exhibit for the Atlas lease document. The fictional delivery date is Friday.')
    cid=post('research/conversations')['id']
    post(f'research/conversations/{cid}/messages',message='What is the fictional delivery date in the Atlas lease document?',scope='firm_documents',case_id=case_id)
    go('law')
    page.locator('.research-main').wait_for()
    assert page.locator('#research-history-pane').is_hidden() and page.locator('#answer-evidence').is_hidden()
    click(t('History','السجل'))
    page.locator('.research-conversation').first.wait_for()
    shot('history')
    page.locator('.research-conversation').first.click()
    page.locator('.research-main').wait_for()
    click(t('Evidence','الأدلة والمصادر'))
    page.locator('#answer-evidence').wait_for()
    assert page.locator('.research-main').is_hidden() and page.locator('#research-history-pane').is_hidden()
    page.locator('.research-inspect-action').first.wait_for()
    shot('evidence')
    page.locator('.research-inspect-action').first.click()
    page.locator('.research-inspector-passage').wait_for()
    assert 'fictional delivery' in page.inner_text('.research-inspector-passage')
    assert page.locator('.research-evidence-cards').is_hidden()
    shot('research')
    page.keyboard.press('Escape')
    assert page.locator('#research-source-inspector').is_hidden()
    assert not errors,errors


with TemporaryDirectory() as tmp,sync_playwright() as pw:
    root=Path(tmp).resolve()/'office'
    initialize(root,'Example Office','Nour',email,password,phrase)
    ready=Queue()
    worker=Thread(target=launch,args=(root,phrase),kwargs={'on_ready':lambda url,s:ready.put((url,s))},daemon=True)
    worker.start()
    url,server=ready.get(timeout=20)
    try:
        browser=pw.chromium.launch(channel='chrome')
        for lang in ('en','ar'):
            page=browser.new_page(viewport=dict(width=1440,height=940))
            try:
                review(page,url,lang)
            except Exception:
                page.screenshot(path=output/'failure.png')
                print(page.inner_text('#toast')[:120],flush=True)
                raise
            page.close()
        browser.close()
    finally:
        server.should_exit=True
        worker.join(10)
