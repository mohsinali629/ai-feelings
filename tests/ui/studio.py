"""Run separately with Playwright and Chromium. Uses only synthetic local input."""

import os
import secrets
import threading
import unittest

from playwright.sync_api import expect, sync_playwright

from ai_feelings import EmotionalEngine
from ai_feelings.api import server
from ai_feelings.personality import PRESETS


class Studio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        driver = sync_playwright().start()
        cls.addClassCleanup(driver.stop)
        cls.browser = driver.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.engine = EmotionalEngine()
        self.addCleanup(self.engine.close)
        token = secrets.token_urlsafe()
        http = server(self.engine, token, 0, True)
        threading.Thread(target=http.serve_forever, args=(0.02,), daemon=True).start()
        self.addCleanup(http.server_close)
        self.addCleanup(http.shutdown)
        self.page = p = self.browser.new_page(viewport={"width": 1440, "height": 975})
        self.addCleanup(p.close)
        p.set_default_timeout(5000)
        self.url = f"http://127.0.0.1:{http.server_port}/"
        p.goto(self.url + "#" + token)
        expect(p.locator("#bars")).to_contain_text("Neutral")
        self.text = p.locator("#message")
        self.submit = p.locator(".primary")
        self.error = p.locator("#error")
        self.rows = p.locator("#history li")

    def test_profiles(self):
        p = self.page
        self.assertEqual(
            p.locator("#persona option").all_text_contents(), list(PRESETS)
        )
        seen = []

        def hold(route):
            seen.append(route)

        p.route("**/interactions", hold)
        with p.expect_request("**/interactions"):
            p.get_by_text("Praise", exact=True).click()
        p.select_option("#persona", "calm")
        p.select_option("#persona", "confident")
        seen[0].continue_()
        p.wait_for_function(
            "() => document.querySelector('#raw').textContent.includes('confident')",
            timeout=4000,
        )
        self.assertEqual(self.engine.get_personality("local")["name"], "confident")
        expect(p.locator("#persona")).to_have_value("confident")

    def test_failed_draft(self):
        p = self.page
        ids = []

        def fail(route):
            ids.append(route.request.post_data_json.get("event_id"))
            if len(ids) == 1:
                route.fetch()
                route.fulfill(status=503, body="{}")
            else:
                route.continue_()

        p.route("**/interactions", fail)
        self.text.fill("Thanks")
        self.submit.click()
        expect(self.error).not_to_be_empty()
        expect(self.text).to_have_value("Thanks")
        self.submit.click()
        expect(self.rows).to_have_count(1)
        expect(self.text).to_have_value("")
        self.assertEqual(len(set(ids)), 1)
        self.assertTrue(ids[0])
        self.assertEqual(len(ids), 2)

    def test_newer_draft(self):
        p = self.page
        pending = []
        p.route("**/interactions", lambda route: pending.append(route), times=1)
        self.text.fill("I won")
        with p.expect_request("**/interactions"):
            self.submit.click()
        self.text.fill("A new message")
        pending[0].fulfill(status=503, body="{}")
        expect(self.error).not_to_be_empty()
        expect(self.text).to_have_value("A new message")
        p.locator("#retry button").click()
        expect(self.rows).to_have_count(1)
        expect(self.text).to_have_value("A new message")
        p.click("#reset")
        expect(self.text).to_have_value("")
        expect(self.rows).to_have_count(0)
        expect(p.locator("#retry button")).to_have_count(0)

    def test_refresh_failure(self):
        self.page.route(
            "**/export", lambda r: r.fulfill(status=503, body="{}"), times=1
        )
        self.text.fill("Thanks")
        self.submit.click()
        expect(self.error).to_contain_text("saved")
        expect(self.page.locator("#retry button")).to_have_count(0)
        self.assertEqual(len(self.engine.export_user_data("local")["history"]), 1)

    def test_controls(self):
        p = self.page
        for width in (1440, 375):
            p.set_viewport_size({"width": width, "height": 850})
            for i, button in enumerate(p.locator("#scenarios button").all(), 1):
                button.click()
                expect(self.rows).to_have_count(i)
                self.assertLessEqual(
                    p.evaluate("document.documentElement.scrollWidth"), width
                )
            self.assertEqual(i, 7)
            p.click("#clear")
            expect(self.rows).to_have_count(0)
        p.goto(self.url + "#expired")
        p.reload()
        expect(self.error).to_contain_text("private link")


if __name__ == "__main__":
    unittest.main()
