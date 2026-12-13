"""Use the local static server and an isolated Chrome profile to verify 拾页."""

import os
import tempfile
from pathlib import Path
from datetime import datetime, timedelta, timezone

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"
URL = "http://127.0.0.1:4173"
ZONE = timezone(timedelta(hours=8))
START = datetime(2026, 12, 13, 10, 0, tzinfo=ZONE)
BODY = "午后整理实验笔记，我把未核实的读数圈了起来。\n下次交接时，先说清楚哪三项还需复测。<em>原文符号</em>"
CUE = "下一次交接前要提醒自己什么？"
THOUGHT = "先圈出未确认的数据，再说明要复测的三项。"
USE = "周五交接会上，把待复测项目写在第一行。"
results = []
errors = []
external = []


def passed(message):
    results.append(message)
    print("PASS", message, flush=True)


def button(page, name):
    return page.get_by_role("button", name=name, exact=True)


def start(browser_type, profile, days=0, width=1365, height=850):
    context = browser_type.launch_persistent_context(
        profile,
        channel="chrome",
        viewport={"width": width, "height": height},
        timezone_id="Asia/Singapore",
        locale="zh-CN",
        args=["--disable-crash-reporter"],
    )

    def local_only(route):
        if not route.request.url.startswith(URL + "/"):
            external.append(route.request.url)
            route.abort()
            return
        route.continue_()

    context.route("**/*", local_only)
    page = context.pages[0]
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.clock.install(time=START + timedelta(days=days))
    page.goto(URL)
    expect(page.get_by_role("heading", name="回想工作台")).to_be_visible()
    return context, page


def open_library(page):
    page.locator('nav [data-view="library"]').click()


def run(browser_type, profile):
    context, page = start(browser_type, profile)
    expect(page.locator(".paper-card .badge")).to_have_count(3)
    page.screenshot(path=EVIDENCE / "workbench.png")
    button(page, "收下一段文字").click()
    page.get_by_label("原文", exact=True).fill("   ")
    button(page, "保存收藏").click()
    expect(page.locator("dialog")).to_be_visible()
    page.get_by_label("原文", exact=True).fill(BODY)
    page.locator("#cue").fill(CUE)
    button(page, "保存收藏").click()
    expect(page.locator("dialog")).not_to_be_visible()
    open_library(page)
    expect(page.locator(".paper-card")).to_have_count(4)
    button(page, "移除示例").click()
    button(page, "取消").click()
    expect(page.locator(".paper-card")).to_have_count(4)
    button(page, "移除示例").click()
    page.locator("dialog").get_by_role("button", name="移除示例").click()
    expect(page.locator(".paper-card")).to_have_count(1)
    expect(page.locator(".card-foot")).to_contain_text("12月14日回想")
    passed("拒绝空白输入，保存多行中文，只移除明确标记的示例，个人文字保留。")
    context.close()

    context, page = start(browser_type, profile, days=1)
    button(page, "开始回想").click()
    expect(page.get_by_role("heading", name=CUE)).to_be_visible()
    expect(page.locator("main")).not_to_contain_text("未核实的读数")
    page.locator("#thought").fill(THOUGHT)
    context.close()
    context, page = start(browser_type, profile, days=1)
    button(page, "继续回想").click()
    expect(page.locator("#thought")).to_have_value(THOUGHT)
    button(page, "翻开原文").click()
    expect(page.locator(".original")).to_have_text(BODY)
    expect(page.locator(".original em")).to_have_count(0)
    page.locator("#use").fill(USE)
    page.screenshot(path=EVIDENCE / "recall.png")
    button(page, "三天后再想").click()
    expect(page.locator(".hero")).to_contain_text("12月17日")
    passed(
        "两次完全关闭并重启 Chrome 后，收藏、次日到期状态和未完成的回想草稿均可续接。"
    )
    passed("翻开前隐藏原文，翻开后逐字保留换行和 HTML 字面量，保存手记后延至第三天。")

    button(page, "回想手记").click()
    expect(page.locator(".entry")).to_contain_text(THOUGHT)
    expect(page.locator(".entry")).to_contain_text(USE)
    page.locator("summary").click()
    expect(page.locator("details p")).to_have_text(BODY)
    open_library(page)
    page.get_by_role("searchbox").fill("复测")
    expect(page.locator(".paper-card")).to_have_count(1)
    page.get_by_role("searchbox").fill("不存在的词")
    expect(page.locator(".paper-card")).to_have_count(0)
    page.get_by_role("searchbox").fill("")
    page.locator(".paper-card").click()
    button(page, "编辑").click()
    page.locator("#cue").fill("")
    page.locator("#body").fill(BODY + "（已补充）")
    button(page, "保存修改").click()
    page.locator("summary").click()
    expect(page.locator("details p")).to_have_text(BODY)
    passed("搜索可命中原文，修改收藏后，旧手记仍保留回想当时的原文。")
    context.close()

    context, page = start(browser_type, profile, days=3)
    expect(button(page, "开始回想")).to_have_count(0)
    context.close()
    context, page = start(browser_type, profile, days=4, width=390, height=844)
    expect(button(page, "开始回想")).to_be_visible()
    page.screenshot(path=EVIDENCE / "mobile.png")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    button(page, "开始回想").click()
    expect(page.get_by_role("heading", level=1)).to_contain_text("午后整理实验笔记")
    expect(page.locator("main")).not_to_contain_text("下次交接时")
    button(page, "翻开原文").click()
    button(page, "明天再想").click()
    expect(page.locator(".hero")).to_contain_text("12月18日")
    passed("模拟日历跨日，提前一天尚未到期，第三天再次出现。无线索也能凭原文开头回想。")
    passed("390 像素宽度下首页无横向溢出，可完成揭示原文和安排明天再想。")

    open_library(page)
    button(page, "清空全部").click()
    button(page, "取消").click()
    expect(page.locator(".paper-card")).to_have_count(1)
    button(page, "清空全部").click()
    page.locator("dialog").get_by_role("button", name="清空全部").click()
    page.reload()
    expect(page.locator(".paper-card")).to_have_count(0)
    expect(button(page, "收下文字")).to_be_visible()
    button(page, "回想手记").click()
    expect(page.locator(".entry")).to_have_count(0)
    passed("取消清空会保留收藏，确认后原文和手记均清除，刷新后示例不再出现。")
    assert not external, external
    assert not errors, errors
    passed("全流程仅请求本机静态服务，页面无未捕获的 JavaScript 异常。")
    print("Chrome", context.browser.version)
    context.close()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".browser-check-") as work:
        os.environ["TMPDIR"] = work
        with sync_playwright() as playwright:
            run(playwright.chromium, str(Path(work) / "profile"))
