"""Opt-in Chrome acceptance check. No writes to real offices or the OS credential store."""
from contextlib import ExitStack
import sys
from pathlib import Path
from queue import Queue
from tempfile import TemporaryDirectory
from threading import Thread
from unittest.mock import patch

from cryptography.fernet import Fernet
from playwright.sync_api import sync_playwright

import desktop_profile
import desktop_setup
from standalone import isolated_environment


def check():
    if sys.platform not in ("darwin", "win32"):
        raise RuntimeError("Requires a supported desktop OS")
    isolated_environment()
    urls = Queue()
    def opened(url):
        urls.put(url)
        return True

    with ExitStack() as stack:
        home = Path(stack.enter_context(TemporaryDirectory())).resolve()
        stack.enter_context(patch.object(Path, "home", return_value=home))
        stack.enter_context(patch("webbrowser.open", opened))
        stack.enter_context(patch.object(desktop_profile, "_mac_key", return_value=Fernet.generate_key()))
        pw = stack.enter_context(sync_playwright())
        browser = pw.chromium.launch(channel="chrome", headless=True)
        stack.callback(browser.close)
        page = browser.new_page()
        page.set_default_timeout(8000)
        page.on("pageerror", lambda error: print("Browser error", error))
        thread = Thread(target=desktop_setup.main, daemon=True)
        thread.start()
        page.goto(urls.get(timeout=12))
        assert page.locator("img").evaluate("el=>el.naturalWidth") > 0
        page.select_option("#language", "en")
        page.fill("[name=firm]", "Fictional Office")
        page.click("#next")
        email = "owner@example.test"
        password = "Fictional-Owner-2026!"
        phrase = "Fictional-Recovery-2026!"
        for name, value in dict(owner="Example", email=email, password=password).items():
            page.fill(f"[name={name}]", value)
        page.click("#next")
        page.fill("[name=phrase]", phrase)
        page.fill("[name=confirm]", phrase)
        page.check("[name=safe]")
        page.check("[name=remember]")
        page.click("#next")
        page.wait_for_selector("input[type=email]", timeout=20000)
        assert phrase.encode() not in desktop_profile.profile().read_bytes()
        home_url = page.url
        assert urls.empty() and len(page.context.pages)==1
        page.wait_for_selector('input[type=email]')
        assert page.locator('html').get_attribute('lang') == 'en'
        print("First launch and English sign-in passed", flush=True)
        assert page.request.post(home_url+"admin/desktop-maintenance").status in (401, 403)
        login = page.request.post(home_url+"login", data=dict(email=email,password=password))
        assert login.ok, login.status
        csrf = next(cookie['value'] for cookie in page.context.cookies() if cookie['name']=='lc_csrf')
        assert page.request.post(home_url+"admin/desktop-maintenance").status == 403
        result = page.request.post(home_url+"admin/desktop-maintenance", headers={"X-CSRF-Token":csrf})
        assert result.ok, result.status
        page.goto(urls.get(timeout=15))
        page.fill("[name=phrase]", phrase)
        page.click("#next")
        page.locator("#setup").wait_for(state="hidden")
        assert "Backup verified" in page.inner_text("#result")
        thread.join(10)
        assert not thread.is_alive()
        print("Authenticated offline backup and CSRF checks passed", flush=True)
        thread = Thread(target=desktop_setup.main, daemon=True)
        thread.start()
        url = urls.get(timeout=15)
        assert "#" not in url
        page = browser.new_page()
        page.goto(url)
        page.wait_for_selector('input[type=email]')
        assert page.locator('#setup').count() == 0
        assert page.locator('html').get_attribute('lang') == 'en'
        import app
        app.app.state.desktop_server.should_exit = True
        thread.join(10)
        assert not thread.is_alive()
        print("Second launch went directly to login", flush=True)


if __name__ == "__main__":
    check()
