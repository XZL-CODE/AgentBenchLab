"""Exercise the real UI with a temporary browser profile and a local-only server."""

import os
import tempfile
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"
WORK = ROOT / ".work"
WORK.mkdir(exist_ok=True)
EVIDENCE.mkdir(exist_ok=True)
os.environ["TMPDIR"] = str(WORK)
os.environ["XDG_CACHE_HOME"] = str(WORK / "cache")
TEXT = (
    "做用户访谈时，最有价值的线索是上一次真实发生的行为。"
    "\n先问「上次遇到这个问题是什么时候？」再追问当时做了什么。"
)
NOTE = "周四访谈：从最近一次退货聊起。"
SECOND = "秋天的窗边有一枝桂花。🌿\n<em>散步</em> & A+B"
KEY = "shiye.library.v1"


class SilentHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@contextmanager
def session(browser, profile, origin, when):
    context = browser.launch_persistent_context(
        str(profile),
        headless=True,
        args=["--disable-background-networking"],
        viewport={"width": 1440, "height": 900},
        timezone_id="Asia/Singapore",
        permissions=["clipboard-read", "clipboard-write"],
    )
    errors = []
    outside = []

    def local_only(route):
        if route.request.url.startswith(origin + "/"):
            route.continue_()
        else:
            outside.append(route.request.url)
            route.abort()

    try:
        context.route("**/*", local_only)
        page = context.pages[0]
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_default_timeout(4500)
        page.clock.set_fixed_time(when)
        page.goto(origin + "/")
        yield page
        assert not errors, errors
        assert not outside, outside
    finally:
        context.close()


def click(page, name, parent=""):
    page.locator(f'{parent} [data-action="{name}"]:visible').click()


def save(page, text, question="", source=""):
    page.locator(".add").click()
    for field, value in (("text", text), ("question", question), ("source", source)):
        page.fill(f'[name="{field}"]', value)
    page.click("#editor .primary")
    expect(page.locator("#panel")).not_to_be_visible()
    expect(page.locator("#hero")).to_be_visible()


def items(page):
    return page.evaluate("(key) => JSON.parse(localStorage.getItem(key)).items", KEY)


def capture(page, name):
    expect(page.locator("#toast")).not_to_be_visible()
    page.screenshot(path=EVIDENCE / f"{name}.png", full_page=True)


def check_width(page):
    assert page.evaluate(
        "document.documentElement.scrollWidth <= window.innerWidth && "
        "[...document.querySelectorAll('dialog[open]')].every(el => "
        "el.scrollWidth <= el.clientWidth)"
    )


def run(browser, profile, origin):
    first = "2026-12-13T02:00:00Z"
    with session(browser, profile, origin, first) as page:
        print(page.evaluate("navigator.userAgent"))
        expect(page.locator("#today .sample")).to_have_count(4)
        capture(page, "home")
        for width in (320, 390, 768, 1024, 1440):
            page.set_viewport_size(
                {"width": width, "height": 844 if width < 900 else 900}
            )
            check_width(page)
            if width == 390:
                capture(page, "mobile")
        click(page, "skip")
        swapped = page.inner_text(".prompt")
        page.reload()
        assert page.inner_text(".prompt") == swapped
        click(page, "reveal")
        click(page, "close", "#panel")
        assert not any(item["reviews"] for item in items(page))
        print(
            "PASS 4 labeled examples, 5 viewport widths, skip persists, reveal alone does not rate"
        )

        save(page, TEXT, source="观察手记 · 第 6 页")
        expect(page.locator(".blank")).to_have_count(1)
        expect(page.locator("#today .sample")).to_have_count(0)
        assert len(items(page)) == 5
        assert "上一次真实发生的行为" not in page.inner_text("#today")
        save(page, SECOND, "窗边有什么？")
        expect(page.locator(".prompt")).to_have_text("窗边有什么？")
        click(page, "skip")
        expect(page.locator(".blank")).to_have_count(1)
        click(page, "reveal")
        assert page.text_content(".full-text") == TEXT
        assert page.text_content(".full-text mark") == "上一次真实发生的行为"
        page.fill("#note", NOTE)
        capture(page, "review")
        click(page, "copy", "#panel")
        assert page.evaluate("navigator.clipboard.readText()") == TEXT
        click(page, "forgot")
        assert items(page)[1]["due"] == "2026-12-14"
        click(page, "reveal")
        assert page.text_content(".full-text") == SECOND
        assert not page.locator(".full-text em").count()
        click(page, "remember")
        assert items(page)[0]["due"] == "2026-12-16"
        expect(page.locator(".hint")).to_contain_text("12月14日")
        print(
            "PASS new Chinese text, automatic gap, exact answer and clipboard, custom question, markup as text"
        )
        print(
            "PASS 2026-12-13 two personal reviews, next due 12-14 and 12-16, note entered"
        )

    with session(browser, profile, origin, first) as page:
        expect(page.locator(".hint")).to_contain_text("12月14日")
        assert len(items(page)) == 6
        assert items(page)[1]["reviews"][0]["note"] == NOTE
        page.click("nav [href='#library']")
        expect(page.locator("#results .card")).to_have_count(6)
        click(page, "clear-demo", "#results")
        click(page, "cancel")
        assert len(items(page)) == 6
        click(page, "clear-demo", "#results")
        click(page, "confirm")
        assert [item["text"] for item in items(page)] == [SECOND, TEXT]
        page.fill("input[type=search]", "A+B")
        expect(page.locator("#results .card")).to_have_count(1)
        page.fill("input[type=search]", "观察 退货")
        expect(page.locator("#results .card")).to_have_count(1)
        expect(page.locator("#results mark")).to_have_text(["退货", "观察"])
        click(page, "detail", "#results")
        expect(page.locator(".record p")).to_be_visible()
        expect(page.locator(".record p")).to_have_text(NOTE)
        capture(page, "reopened")
        click(page, "edit")
        page.fill("[name=source]", "访谈课 · 第 6 页")
        page.click("#editor .primary")
        expect(page.locator(".source")).to_contain_text("访谈课")
        assert items(page)[1]["reviews"][0]["note"] == NOTE
        click(page, "close", "#panel")
        page.fill("input[type=search]", "完全不存在")
        expect(page.locator("#results .card")).to_have_count(0)
        print(
            "PASS browser process restarted, notes and dates retained, sample removal isolated, literal/multi-field search, edit"
        )

    with session(browser, profile, origin, "2026-12-14T01:00:00Z") as page:
        expect(page.locator(".count")).to_contain_text("1 条")
        expect(page.locator(".blank")).to_have_count(1)
        capture(page, "next-day")
        click(page, "reveal")
        expect(page.locator(".full-text mark")).to_have_text("上一次真实发生的行为")
        click(page, "remember")
        assert items(page)[1]["due"] == "2026-12-17"
        assert len(items(page)[1]["reviews"]) == 2
        print(
            "PASS simulated 2026-12-14 only forgotten item due, same gap, now due 12-17"
        )

    with session(browser, profile, origin, "2026-12-16T02:00:00Z") as page:
        expect(page.locator(".prompt")).to_have_text("窗边有什么？")
        click(page, "reveal")
        expect(page.locator('[data-action="remember"]')).to_contain_text("7 天")
        click(page, "remember")
        assert items(page)[0]["due"] == "2026-12-23"
        print(
            "PASS simulated 2026-12-16 custom question returns on schedule, next interval 7 days"
        )
        page.set_viewport_size({"width": 360, "height": 760})
        long_text = "多行笔记与表情🌟。这段内容来自我的访谈记录。\n" * 600
        save(page, long_text)
        check_width(page)
        click(page, "reveal")
        check_width(page)
        assert page.text_content(".full-text") == long_text
        click(page, "close", "#panel")
        page.click("nav [href='#library']")
        page.fill("input[type=search]", "多行笔记")
        click(page, "detail", "#results")
        click(page, "delete")
        click(page, "confirm")
        assert len(items(page)) == 2
        click(page, "settings")
        click(page, "clear", "#panel")
        click(page, "confirm")
        page.goto(origin + "/")
        assert items(page) == []
        expect(page.locator(".prompt")).to_have_text("留下一段想记住的话")
        save(page, "清除后可以继续记录。")
        assert len(items(page)) == 1
        print(
            "PASS mobile long text with 600 lines, delete one, clear all, reload without reseeding, add again"
        )
        print(
            "PASS no uncaught page errors or off-origin requests during checked sessions"
        )


if __name__ == "__main__":
    handler = partial(SilentHandler, directory=str(ROOT))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            with tempfile.TemporaryDirectory(
                dir=WORK
            ) as folder, sync_playwright() as engine:
                run(
                    engine.chromium,
                    Path(folder),
                    f"http://127.0.0.1:{server.server_port}",
                )
        finally:
            server.shutdown()
