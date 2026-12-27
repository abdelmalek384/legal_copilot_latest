"""Run against an isolated fictional desktop office with Chrome at default zoom."""
from datetime import date, timedelta
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from queue import Queue
from threading import Thread
from playwright.sync_api import sync_playwright
from standalone import isolated_environment
from desktop_setup import initialize, launch

output = Path(os.environ['REVIEW_OUTPUT'])
before = output.name == 'before'
output.mkdir(parents=True, exist_ok=True)
isolated_environment()
email = 'owner@example.test'
password = 'Example-Owner-2026!'
phrase = 'Fictional-Recovery-2026!'
pages = 'dash clients cases calendar library law finance access settings'.split()


def seed(page, url):
    csrf = next(c['value'] for c in page.context.cookies() if c['name']=='lc_csrf')
    def post(path, **data):
        result = page.request.post(url+path, data=data, headers={'X-CSRF-Token':csrf})
        assert result.ok, (path, result.status, result.text()[:180])
        return result.json()
    for i, (client, title) in enumerate([('شركة النور التجريبية','مراجعة عقد التوريد'),('Atlas Example','Lease review'),('مؤسسة الأفق التجريبية','مراجعة اتفاقية')]):
        cid = post('cases',title=title,client=client,court='Cairo',circuit='4',stage='Trial')['id']
        day = (date.today()+timedelta(days=i+1)).isoformat()
        post(f'cases/{cid}/tasks',title='Review exhibits',due=day)
        post(f'cases/{cid}/sessions',date=day)
        post('documents/library',location='case',case_id=cid,name=title+'.txt',text='Fictional example document for review only.',category='contract')
        invoice = post(f'cases/{cid}/invoices',lines=[dict(description='Consultation',unit_price_piasters=75000)])
        post(f'invoices/{invoice["id"]}/issue')


def interactions(page):
    from io import BytesIO
    from docx import Document
    def go(name):
        page.locator(f'#side [data-page="{name}"]').click()
        page.wait_for_selector(f'#main[data-page="{name}"]')

    def click(label):
        page.get_by_role('button',name=label,exact=True).first.click()

    def snapshot(label):
        page.screenshot(path=output/f'action-{label}.png')

    page.on('dialog',lambda dialog:dialog.accept())
    go('clients')
    click('+ New client profile')
    page.fill('[name=name]','Example Studio')
    click('Check conflicts')
    page.locator('[role=dialog] [role=status] h3').wait_for()
    snapshot('conflicts')
    click('Save profile')
    page.locator('section.card').filter(has_text='Example Studio').last.get_by_text('Edit profile').click()
    page.fill('[name=phone]','01000000222')
    click('Save profile')
    page.get_by_text('01000000222',exact=False).first.wait_for()
    go('cases')
    click('+ New case')
    page.fill('[name=title]','Fictional lease')
    page.fill('[name=client]','Example Studio')
    click('Save case')
    page.locator('[role=dialog]').wait_for(state='hidden')
    print('client creation, conflict search, profile edit and case creation passed',flush=True)
    go('calendar')
    click('Hearing details')
    page.get_by_label('Decision',exact=True).fill('Fictional decision')
    page.get_by_label('Official notes').fill('Fixture note')
    click('Save')
    page.get_by_text('Fictional decision',exact=False).last.wait_for()
    snapshot('hearing')
    click('Tasks')
    click('+ Task')
    page.get_by_label('Case',exact=True).last.select_option(index=1)
    page.get_by_label('Task',exact=True).fill('Prepare file')
    click('Save')
    page.get_by_text('Prepare file').first.wait_for()
    snapshot('tasks')
    print('hearing edit and task creation passed',flush=True)
    go('library')
    click('+ Upload document')
    page.get_by_label('Client',exact=True).select_option(index=1)
    page.get_by_label('Destination',exact=True).select_option(index=1)
    doc=Document()
    doc.add_paragraph('Fictional attachment')
    buf=BytesIO()
    doc.save(buf)
    page.locator('input[type=file]').first.set_input_files(dict(name='Review.docx',mimeType='application/vnd.openxmlformats-officedocument.wordprocessingml.document',buffer=buf.getvalue()))
    click('Save')
    click('Review.docx')
    page.get_by_text('Fictional attachment').wait_for()
    snapshot('document')
    click('Version history')
    page.get_by_text('v1 ·',exact=False).first.wait_for()
    print('document upload, text preview and history passed',flush=True)
    go('finance')
    click('+ New invoice')
    page.get_by_label('Case',exact=True).select_option(index=1)
    page.get_by_label('Unit price EGP').fill('99.25')
    click('+ Expenses')
    page.get_by_label('Unit price EGP').last.fill('11.25')
    page.get_by_label('Discount EGP').fill('10.25')
    snapshot('draft')
    click('Save draft')
    click('Edit')
    page.get_by_label('Discount EGP').fill('10.50')
    click('Save draft')
    click('Issue')
    page.locator('tr').filter(has_text='100.00 EGP').first.get_by_text('Payment').click()
    page.get_by_label('Full or partial payment').fill('30.50')
    click('Record payment')
    page.get_by_text('69.50 EGP',exact=True).first.wait_for()
    snapshot('payment')
    print('draft, edit, discount, issue, partial payment and balance passed',flush=True)
    go('law')
    click('History')
    click('History')
    click('Evidence')
    page.locator('.research-evidence-panel').wait_for()
    click('Close sources')
    page.locator('.research-composer textarea').first.fill('ما رقم الطلب التجريبي؟')
    with page.expect_response(lambda r:r.url.endswith('/messages') and r.request.method=='POST') as response:
        page.locator('[data-research-send]').click()
    assert response.value.json()['abstained']
    snapshot('abstention')
    go('settings')
    click('Research settings')
    page.get_by_label('Provider',exact=True).select_option('local')
    assert page.get_by_label('Model',exact=True).is_visible()
    page.get_by_label('Provider',exact=True).select_option('offline')
    assert not page.get_by_label('Model',exact=True).is_visible()
    snapshot('provider')
    print('research, offline abstention, history, evidence and provider controls passed',flush=True)
    go('access')
    page.get_by_text('Email invitation (optional)',exact=True).click()
    page.get_by_label('Email',exact=True).first.wait_for()
    snapshot('invite')
    from unittest.mock import patch
    import secrets
    page.get_by_label('Email',exact=True).first.fill('invited@example.test')
    page.get_by_label('Sender Gmail').fill('fixture@gmail.com')
    page.get_by_label('App password').fill('abcdefghijklmnop')
    with patch('identity_email.smtplib.SMTP_SSL') as relay, patch('identity_email.smtplib.SMTP',side_effect=AssertionError):
        with page.expect_response(lambda r:r.url.endswith('/invitations') and r.request.method=='POST') as delivery:
            click('Send invitation')
        assert delivery.value.ok, delivery.value.status
        message=relay.return_value.__enter__.return_value.send_message.call_args.args[0]
        token=message.get_content().strip().splitlines()[-1]
        assert len(token)>32 and token not in delivery.value.text()
    guest=page.context.browser.new_page()
    guest.goto(page.url)
    guest.locator('[data-lang-switch]').first.click()
    guest.get_by_role('tab',name='Accept invitation').click()
    guest.get_by_label('Invitation code').fill(token)
    guest.get_by_label('Name',exact=True).fill('Zed Example')
    guest.get_by_label('New password').fill(secrets.token_urlsafe(24))
    with guest.expect_response(lambda r:r.url.endswith('/invitations/accept/new')) as accepted:
        guest.get_by_role('button',name='Accept and create account').click()
    assert accepted.value.ok,accepted.value.status
    guest.close()
    print('Invitation accepted through isolated mail relay',flush=True)
    go('access')
    page.locator('.people-list button').filter(has_text='Maya Example').click()
    click('Disable membership')
    click('Reactivate membership')
    page.get_by_placeholder('Client or matter name').fill('Lease')
    click('Find matters')
    click('Assign now')
    page.locator('input[name="cases.view"]').check()
    click('Preview and save')
    page.wait_for_timeout(600)
    assert not page.locator('#toast:visible').count(),page.inner_text('#toast')
    snapshot('permissions')
    print('administrator membership and permission controls passed',flush=True)


def startup_review(browser):
    from desktop_browser import PAGE
    for language, width in [('ar',390), ('en',1440)]:
        page = browser.new_page(viewport=dict(width=width,height=900))
        page.set_default_timeout(5000)
        html = PAGE.replace('NONCE','fixture').replace('MODE','new').replace('LANGUAGE',language)
        page.route('https://office.test/**', lambda route: route.fulfill(content_type='text/html',body=html))
        page.goto('https://office.test/#fictional')
        assert not page.evaluate('location.hash')
        page.screenshot(path=output/f'startup-{language}.png')
        page.fill('[name=firm]','Example Office')
        page.click('#next')
        assert page.locator('#stages [aria-current=step]').inner_text().startswith('2')
        page.click('#back')
        assert page.input_value('[name=firm]')=='Example Office'
        page.click('#next')
        page.fill('[name=owner]','Example')
        page.fill('[name=email]',email)
        page.fill('[name=password]',password)
        page.click('#next')
        assert page.locator('#stages [aria-current=step]').inner_text().startswith('3')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.fill('[name=phrase]',phrase)
        page.fill('[name=confirm]',phrase)
        page.check('[name=safe]')
        page.evaluate("() => {window.fetch=()=>new Promise(resolve=>window.finish=()=>resolve(new Response('Retry',{status:400})));}")
        page.click('#next')
        assert page.is_visible('#steps') and page.is_disabled('#language')
        page.evaluate('window.finish()')
        page.wait_for_selector('#steps',state='hidden')
        assert page.is_enabled('#next') and page.inner_text('#result')=='Retry'
        page.close()


def capture(browser,url,state,lang,width):
    page = browser.new_page(viewport=dict(width=width,height=900), device_scale_factor=1)
    page.set_default_timeout(6000)
    errors=[]
    page.on('pageerror',lambda error: errors.append(str(error)))
    page.goto(url)
    page.wait_for_selector('input[type=email]')
    if lang=='en':
        page.locator('[data-lang-switch]').first.click()
    if state=='empty':
        page.screenshot(path=output/f'login-{width}-{lang}.png')
    page.fill('input[type=email]',email)
    page.fill('#login-password',password)
    page.click('button[type=submit]')
    page.wait_for_selector('#side')
    if state=='full' and width==1440 and lang=='en' and not os.getenv('REVIEW_HISTORY_ONLY'):
        seed(page,url)
    if output.name=='usability':
        if os.getenv("REVIEW_HISTORY_ONLY"):
            history_review(page)
        else:
            usability(page)
        assert not errors,errors
        page.close()
        return
    if output.name=='actions':
        try:
            interactions(page)
        except Exception:
            page.screenshot(path=output/'failure.png')
            print(errors,page.inner_text('#toast'),flush=True)
            raise
    if not before:
        assert page.locator('#side [data-page]').count()==9
        page.locator('.side-switch').click()
        page.locator('.side-switch').click()
    for name in ([] if output.name in ('actions','usability') else pages):
        button=page.locator(f'#side [data-page="{name}"]')
        if not button.is_visible():
            if before:
                page.locator('.nav-more summary').click()
            else:
                page.locator('.side-switch').click()
        button.click()
        if not before:
            page.wait_for_selector(f'#main[data-page="{name}"]')
        page.wait_for_timeout(300)
        assert not page.locator('.page-load-error').count(), (name,page.inner_text('#main')[:240])
        assert page.locator('html').get_attribute('dir')==('rtl' if lang=='ar' else 'ltr')
        if page.evaluate('document.documentElement.scrollWidth>innerWidth+2'):
            raise AssertionError(('overflow',state,width,lang,name))
        page.screenshot(path=output/f'{state}-{width}-{lang}-{name}.png')
        if state=='full' and not before and lang=='en':
            if name=='library':
                page.get_by_role('button',name='Lease review.txt').first.click()
                page.get_by_role('button',name='Close preview').click()
                assert not page.locator('.doc-body').count()
                page.get_by_placeholder('Search library').fill('missing')
                page.get_by_role('button',name='Clear search').click()
                assert not page.get_by_placeholder('Search library').input_value()
            if name=='access':
                status=page.get_by_label('Membership status',exact=True)
                status.select_option('suspended')
                page.get_by_text('No matching members').wait_for()
                status.select_option('active')
                assert page.locator('.people-list button').count()==2
            if name=='finance':
                page.get_by_label('Group outstanding balances').select_option('client')
                page.locator('.receivables').get_by_text('Atlas Example').first.wait_for()
            if name=='calendar':
                page.get_by_label('Period',exact=True).select_option('0')
                page.get_by_text('Filters',exact=True).first.click()
                page.get_by_role('button',name='Reset filters').click()
                assert page.get_by_label('Period',exact=True).input_value()=='29'
        if state=='full' and not before and name=='calendar':
            page.get_by_role('button',name='Tasks' if lang=='en' else 'المهام',exact=True).first.click()
            page.wait_for_selector('.task-grid')
            page.screenshot(path=output/f'tasks-{width}-{lang}.png')
        if state=='full' and not before and name=='finance' and width==390 and lang=='ar':
            page.get_by_role('button',name='+ فاتورة جديدة').click()
            page.get_by_label('القضية',exact=True).select_option(index=1)
            page.get_by_label('سعر الوحدة بالجنيه').fill('١٠٠٫٧٥')
            page.get_by_label('الخصم بالجنيه').fill('٠٫٢٥')
            page.screenshot(path=output/'arabic-mobile-draft.png')
            with page.expect_response(lambda r:r.url.endswith('/invoices') and r.request.method=='POST') as draft:
                page.get_by_role('button',name='حفظ المسودة').click()
            assert draft.value.json()['total_piasters']==10050
    assert not errors,errors
    print(state,width,lang,'passed',flush=True)
    page.close()


def history_review(page):
    csrf=next(c['value'] for c in page.context.cookies() if c['name']=='lc_csrf')
    for _ in range(2):
        created=page.request.post(page.url.split('#')[0].rstrip('/')+'/research/conversations',
                                  headers={'X-CSRF-Token':csrf})
        assert created.ok
    page.locator('#side [data-page=law]').click()
    page.locator('.research-history-toggle').click()
    page.locator('.research-conversation').nth(1).wait_for()
    field=page.get_by_label('Search saved conversations')
    field.fill('#'+str(created.json()['id']))
    assert page.locator('.research-conversation').count()==1
    page.locator('.research-conversation').click()
    active=page.locator('.research-conversation[aria-current=true]')
    page.locator('.research-main').wait_for()
    page.locator('.research-history-toggle').click()
    active.wait_for()
    assert active.evaluate('b=>b.querySelector("small").offsetTop>b.querySelector("span").offsetTop')
    page.get_by_role('button',name='Evidence',exact=True).click()
    page.locator('#answer-evidence').wait_for()
    assert not page.locator('.research-evidence-filters').is_visible()
    page.screenshot(path=output/'evidence.png')
    page.get_by_role('button',name='Close sources',exact=True).click()
    assert not page.locator('#answer-evidence').is_visible()
    print('Research history and evidence passed',flush=True)


def usability(page):
    from docx import Document
    from io import BytesIO
    def go(name):
        page.locator(f'#side [data-page="{name}"]').click()
        page.wait_for_selector(f'#main[data-page="{name}"]')
    def click(name):
        page.get_by_role('button',name=name,exact=True).first.click()
    def shot(name):
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
        page.screenshot(path=output/(name+'.png'))
    page.on('dialog',lambda dialog:dialog.accept())
    go('dash')
    page.wait_for_selector('.dashboard-stats .stat')
    assert len(set(page.locator('.dashboard-stats .stat').evaluate_all(
        'cards=>cards.map(c=>getComputedStyle(c).backgroundColor)')))==4
    shot('overview')
    go('library')
    for location in ('case','client'):
        click('+ Upload document')
        page.get_by_label('Location',exact=True).select_option(location)
        dest=page.get_by_label('Destination',exact=True)
        if location=='case':
            page.get_by_label('Client',exact=True).select_option(label='Atlas Example')
            assert dest.locator('option').count()==2
            assert 'Lease review' in dest.inner_text()
        else:
            options=dest.locator('option').all_text_contents()
            dest.select_option(index=next(i for i,label in enumerate(options) if 'Atlas Example' in label))
        if location=='case':
            dest.select_option(index=1)
        doc=Document()
        doc.add_paragraph('Fictional file for association checks')
        buf=BytesIO()
        doc.save(buf)
        name=location+'-sample.docx'
        page.locator('input[type=file]').first.set_input_files(dict(name=name,
            mimeType='application/vnd.openxmlformats-officedocument.wordprocessingml.document',buffer=buf.getvalue()))
        shot(location+'-upload')
        with page.expect_response(lambda r:'/documents/library/upload?' in r.url) as response:
            click('Save')
        assert response.value.ok
        click(name)
        page.locator('.doc-body').wait_for()
        click('Close preview')
    docs=page.request.get(page.url.split('#')[0].rstrip('/')+'/documents/library').json()['items']
    for kind in ('case','client'):
        item=next(d for d in docs if d['name']==kind+'-sample.docx')
        assert item[kind+'_id'] and not item['client_id' if kind=='case' else 'case_id']
    go('access')
    page.locator('.people-list button').filter(has_text='Maya Example').click()
    page.locator('.permission-grid').wait_for()
    assert not page.locator('.people-list').is_visible()
    shot('member')
    click('Back to users')
    assert page.locator('.people-list').is_visible()
    go('calendar')
    assert not page.get_by_text('All tasks',exact=True).is_visible()
    click('Tasks')
    page.wait_for_selector('.task-grid')
    assert not page.get_by_text('Arabic hearing sheet').count()
    shot('tasks')
    history_review(page)
    page.locator('[data-lang-switch]').first.click()
    page.wait_for_selector('html[dir=rtl]')
    page.set_viewport_size(dict(width=390,height=900))
    go('dash')
    page.wait_for_selector('.dashboard-stats .stat')
    shot('overview-ar')
    print('Focused Phase 2 usability checks passed',flush=True)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        root=Path(tmp).resolve()/'fictional'
        initialize(root,'Atlas • مكتب تجريبي','Nour',email,password,phrase)
        ready=Queue()
        worker=Thread(target=launch,args=(root,phrase),kwargs={'on_ready':lambda url,s:ready.put((url,s))},daemon=True)
        worker.start()
        url,server=ready.get(timeout=20)
        try:
            browser=pw.chromium.launch(channel='chrome')
            if not before and output.name!='usability':
                startup_review(browser)
            for state in (['full'] if before or output.name in ('actions','usability') else ['empty','full']):
                if state=='full' and not before:
                    from desktop_setup import runtime_for
                    import app
                    runtime=runtime_for(root)
                    fid=runtime.control_connection().execute('SELECT id FROM firms').fetchone()[0]
                    uid=runtime.create_global_identity('Maya Example','maya@example.test',app.hash_pw(password))
                    runtime.create_firm_membership(uid,fid,'lawyer')
                    runtime.close_current_thread()
                for width in ([1440] if before or output.name in ('actions','usability') else [1440,390]):
                    for lang in (['en'] if output.name in ('actions','usability') else ['en','ar']):
                        capture(browser,url,state,lang,width)
            browser.close()
        finally:
            server.should_exit=True
            worker.join(10)
