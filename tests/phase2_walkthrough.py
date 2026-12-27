"""Interactive desktop acceptance checks using a temporary fictional office."""
from io import BytesIO
from queue import Queue
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import os
from docx import Document
from playwright.sync_api import sync_playwright
from phase2_review import initialize, launch, email, password, phrase, output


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
    csrf=next(c['value'] for c in page.context.cookies() if c['name']=='lc_csrf')
    def post(path,**data):
        response=page.request.post(url+path,data=data,headers={'X-CSRF-Token':csrf})
        assert response.ok,(path,response.status)
        return response.json()
    from datetime import date, timedelta
    if not ar or walkthrough:
        for name in ['Atlas Example','Beacon Example']:
            for title in ['Lease','Sale']:
                cid=post('cases',title=title+' '+name,client=name)['id']
                post('documents/library',location='case',case_id=cid,category='contract',name=title+' '+name+'.txt',text='Delivery Friday '+name)
    cases=page.request.get(url+'cases').json()
    case_id=next(c['id'] for c in cases if c['title']=='Lease Atlas Example')
    if walkthrough:
        assert page.request.get(url+'static/design-tokens.css').body()==Path('static/design-tokens.css').read_bytes()
        assert 'researchPassage' in page.request.get(url).text()
        post(f'cases/{case_id}/docs', name='Fixture.txt', text='Fictional Orchid delivery Friday.')
        post(f'cases/{case_id}/sessions', date=date.today().isoformat(), note='Orchid')
        go('calendar')
        page.locator('.view-select select').select_option('calendar')
        page.wait_for_selector('.office-month')
        page.bring_to_front()
        print('Ready',url,flush=True)
        while not page.is_closed():
            try:
                page.wait_for_timeout(1000)
            except Exception:
                if not page.is_closed():
                    raise
        return
    page.on('response',lambda r:errors.append(r.url) if r.status>=500 else None)
    go('calendar')
    keyboard=page.keyboard.press
    display=page.locator('.view-select select')
    def reach(locator):
        locator.wait_for()
        for _ in range(150):
            if locator.evaluate("el=>document.activeElement===el"):
                return
            keyboard('Tab')
        raise AssertionError(f'Unreachable with Tab: {locator}')
    def press(locator):
        reach(locator)
        keyboard('Enter')
    tabs=page.locator('.schedule-modes button[aria-pressed]')
    def change(i):
        press(tabs.nth(i))
        page.wait_for_selector(f'.schedule-modes button:nth-child({i+1})[aria-pressed=true]')
        assert tabs.nth(i).evaluate("b=>getComputedStyle(b).backgroundColor")!=tabs.nth(1-i).evaluate("b=>getComputedStyle(b).backgroundColor")
    change(1)
    change(0)
    reach(display)
    keyboard('ArrowDown')
    assert display.input_value()=='calendar',display.input_value()
    keyboard('ArrowDown')
    assert display.input_value()=='agenda'
    keyboard('ArrowUp')
    assert display.input_value()=='calendar'
    day=page.locator('[aria-current=date][data-day]')
    today=day.get_attribute('data-day')
    reach(day.locator('.day-select'))
    arrow='ArrowRight' if not ar else 'ArrowLeft'
    if int(today[-2:])>1:
        arrow='ArrowLeft' if not ar else 'ArrowRight'
    keyboard(arrow)
    assert page.locator('.day-select:focus').get_attribute('data-date')!=today
    dialog=page.locator('dialog[open]')
    for task in (False,True):
        title=('Task ' if task else 'Hearing ')+lang
        if task:
            change(1)
        reach(day.locator('.day-select'))
        keyboard('Tab')
        assert day.locator('.day-add:focus-visible').count()
        keyboard('Enter')
        dialog.wait_for()
        keyboard('Escape')
        dialog.wait_for(state='hidden')
        press(day.locator('.day-add'))
        keyboard("L")
        assert dialog.locator('select').input_value()
        reach(dialog.locator('input:not([type=date])').first)
        page.keyboard.type(title)
        with page.expect_response(lambda r:r.request.method=='POST' and r.url.endswith(('/tasks','/sessions'))) as saved:
            press(dialog.locator('button.primary'))
        assert saved.value.ok
        press(day.get_by_text(title,exact=True))
        reach(dialog.locator('input').first)
        keyboard('End')
        page.keyboard.type(' revised')
        with page.expect_response(lambda r:r.request.method=='PATCH') as edited:
            press(dialog.locator('button.primary'))
        assert edited.value.ok,edited.value.text()
        revised=title+' revised'
        day.get_by_text(revised,exact=True).wait_for()
        if not task:
            press(day.get_by_text(revised,exact=True))
            new_day=(date.fromisoformat(today)+timedelta(days=35)).isoformat()
            dialog.locator('[type=date]').fill('2000-01-01')
            press(dialog.get_by_role('button',name=t('Adjourn hearing','تأجيل الجلسة')))
            assert dialog.locator('[type=date]:invalid').count()
            dialog.locator('[type=date]').fill(new_day)
            dialog.locator('input').last.fill('Witness unavailable')
            shot('adjourn')
            with page.expect_response('**/adjournments') as adj:
                press(dialog.get_by_role('button',name=t('Adjourn hearing','تأجيل الجلسة')))
            assert adj.value.status==201,adj.value.text()
            item=adj.value.json()['session']
            next_day=page.locator(f'[data-day="{new_day}"]')
            next_day.get_by_text(revised,exact=True).wait_for()
            press(next_day.get_by_text(revised,exact=True))
            dialog.get_by_text('Witness unavailable',exact=False).first.wait_for()
            keyboard('Escape')
            press(page.get_by_role('button',name=t('Today','اليوم'),exact=True).first)
            day.wait_for()
        shot('calendar-'+str(task))
    page.set_viewport_size(dict(width=390,height=844))
    press(day.locator('.day-select'))
    shot('mobile')
    press(page.locator('.compact-day-add'))
    keyboard('Escape')
    page.set_viewport_size(dict(width=1440,height=940))
    page.reload()
    page.wait_for_selector('#side')
    go('calendar')
    page.get_by_text('Hearing '+lang+' revised',exact=False).first.wait_for()
    history=page.request.get(url+f"cases/{item['case_id']}/sessions/{item['id']}/history").json()
    assert history['events'][0]['reason']=='Witness unavailable'
    change(1)
    page.get_by_text('Task '+lang+' revised',exact=True).first.wait_for()
    print(lang,'schedule persisted',flush=True)
    go('library')
    client=page.get_by_label(t('Filter client','تصفية بالعميل'))
    client.select_option(label='Atlas Example')
    matter=page.get_by_label(t('Filter case','تصفية بالقضية'))
    assert matter.locator('option').count()==3,matter.inner_text()
    matter.select_option(str(case_id))
    page.get_by_text('Lease Atlas Example.txt',exact=True).wait_for()
    assert 'Beacon Example.txt' not in page.inner_text('.file-browser') and 'Sale Atlas Example.txt' not in page.inner_text('.file-browser')
    shot('documents')
    assert page.request.get(url+'documents/library?mode=metadata&q=Friday').json()['items']==[]
    assert len(page.request.get(url+'documents/library?mode=text&q=Friday&case_id='+str(case_id)).json()['items'])==1
    matter.select_option('')
    client.select_option('')
    page.get_by_text('Sale Beacon Example.txt',exact=True).wait_for()
    if not ar:
        click('+ Upload document')
        page.get_by_label('Location',exact=True).select_option('client')
        dest=page.get_by_label('Destination',exact=True)
        dest.select_option(index=1)
        selected_client=int(dest.input_value())
        doc=Document()
        doc.add_paragraph('Client only memo')
        buf=BytesIO()
        doc.save(buf)
        page.locator('input[type=file]').first.set_input_files(dict(name='Client memo.docx',
            mimeType='application/vnd.openxmlformats-officedocument.wordprocessingml.document',buffer=buf.getvalue()))
        with page.expect_response(lambda r:'/documents/library/upload?' in r.url) as saved:
            click('Save')
        assert saved.value.ok,saved.value.text()
        record=page.request.get(url+'documents/library?mode=metadata&q=Client%20memo').json()['items'][0]
        assert record['client_id']==selected_client and record['case_id'] is None
        page.get_by_role('button',name='Client memo.docx',exact=True).wait_for()
        print('Client-only upload passed',flush=True)
    for ext in (['docx','pdf'] if not ar else ['docx']):
        click(t('+ Upload document','+ رفع مستند'))
        client=page.get_by_label(t('Client','العميل'),exact=True)
        assert page.get_by_label(t('Destination','الوجهة'),exact=True).is_hidden()
        client.select_option(label='Atlas Example')
        dest=page.get_by_label(t('Destination','الوجهة'),exact=True)
        assert dest.locator('option').count()==3 and 'Lease Atlas Example' in dest.inner_text()
        dest.select_option(str(case_id))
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
        if ext=='docx':
            body=page.locator('.doc-body')
            body.scroll_into_view_if_needed()
            rect=body.evaluate('el=>{const r=document.createRange();r.selectNodeContents(el);return r.getClientRects()[0].toJSON()}')
            page.mouse.move(rect['left']+1,rect['top']+6)
            page.mouse.down()
            page.mouse.move(rect['left']+60,rect['top']+6,steps=8)
            page.mouse.up()
            page.locator('.doc-body mark').wait_for()
            click(t('Annotate or edit copy','تعليق أو نسخة عمل'))
            edit=page.locator('.file-browser textarea')
            edit.fill(edit.input_value()+' New comment')
            shot('copy')
            with page.expect_response('**/copies') as copy:
                click(t('Save new copy','حفظ نسخة جديدة'))
            assert copy.value.status==201,copy.value.text()
            page.locator('.doc-body').filter(has_text='New comment').wait_for()
            assert page.request.get(url.rstrip('/')+original).body()==data
            body=page.locator('.doc-body')
            body.scroll_into_view_if_needed()
            rect=body.evaluate('el=>{const r=document.createRange();r.selectNodeContents(el);return r.getClientRects()[0].toJSON()}')
            page.mouse.move(rect['left']+1,rect['top']+6)
            page.mouse.down()
            page.mouse.move(rect['left']+60,rect['top']+6,steps=8)
            page.mouse.up()
            page.locator('.doc-body mark').wait_for()
            click(t('Research document','بحث في المستند'))
            page.locator('blockquote').wait_for()
            shot('passage')
            go('library')
            page.locator('.file-browser').wait_for()
            continue
        click(t('Close preview','إغلاق المعاينة'))
        print(lang,ext,'passed',flush=True)
    post(f'cases/{case_id}/docs',name='Exhibit.txt',text='Fictional exhibit for the Atlas lease document. The fictional delivery date is Friday.')
    cid=post('research/conversations')['id']
    post(f'research/conversations/{cid}/messages',message='What is the fictional delivery date in the Atlas lease document?',scope='firm_documents',case_id=case_id)
    go('law')
    page.locator('.research-main').wait_for()
    assert page.locator('#research-history-pane').is_hidden() and page.locator('#answer-evidence').is_hidden()
    page.locator('.research-corpus-status').filter(has_text=t('no verified','لا توجد')).wait_for()
    page.evaluate('window.scrollTo(0,0)')
    shot('conversation')
    click(t('Search office files','بحث ملفات المكتب'))
    page.locator('.file-browser input[type=search]').fill('Friday')
    page.locator('.file-browser input[type=search]').press('Enter')
    page.get_by_role('button',name='Exhibit.txt',exact=True).first.wait_for()
    page.get_by_label(t('Filter client','تصفية بالعميل')).select_option(label='Atlas Example')
    page.get_by_label(t('Filter case','تصفية بالقضية')).select_option(str(case_id))
    page.get_by_text(t('From case record','من سجل القضية'),exact=False).wait_for()
    page.get_by_role('button',name='Exhibit.txt',exact=True).first.click()
    page.locator('.doc-body').filter(has_text='Friday').wait_for()
    shot('scoped')
    click(t('Back to conversation','العودة للمحادثة'))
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
    if not ar:
        go('access')
        click('+ Add user')
        form=page.locator('.local-account')
        form.locator('input').first.fill('Restricted')
        form.locator('input[type=email]').fill('restricted@example.test')
        form.locator('select').select_option('lawyer')
        for field in form.locator('input[type=password]').all():
            field.fill(password)
        click('Create account')
        page.wait_for_selector('.permission-grid')
        guest=page.context.browser.new_page()
        guest.goto(url)
        guest.fill('input[type=email]','restricted@example.test')
        guest.fill('#login-password',password)
        guest.click('button[type=submit]')
        guest.wait_for_selector('#side')
        for path in [original,original+'/preview',original.removesuffix('/original'),'/documents/search?q=Friday','/research/conversations/'+str(cid)]:
            assert guest.request.get(url.rstrip('/')+path).status in (403,404),path
        guest.close()
    assert not errors,errors


walkthrough=os.getenv('WALKTHROUGH')=='1'
with TemporaryDirectory() as tmp,sync_playwright() as pw:
    root=Path(tmp).resolve()/'office'
    initialize(root,'Example Office','Nour',email,password,phrase)
    ready=Queue()
    worker=Thread(target=launch,args=(root,phrase),kwargs={'on_ready':lambda url,s:ready.put((url,s))},daemon=True)
    worker.start()
    url,server=ready.get(timeout=20)
    try:
        browser=pw.chromium.launch(channel='chrome',headless=not walkthrough)
        for lang in (['ar'] if walkthrough else ['en','ar']):
            page=browser.new_page(viewport=dict(width=1440,height=940))
            try:
                review(page,url,lang)
            except Exception:
                page.screenshot(path=output/'failure.png')
                print(page.inner_text('#toast')[:120],flush=True)
                raise
            if not page.is_closed():
                page.close()
        browser.close()
        print('Walkthrough closed' if walkthrough else 'Both languages passed',flush=True)
    finally:
        server.should_exit=True
        worker.join(10)
