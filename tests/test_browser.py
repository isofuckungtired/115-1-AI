"""Run with the dev requirements and Chrome, Edge or Playwright Chromium."""

import os
import shutil
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server

from app import app


class BrowserFlow(unittest.TestCase):
    def test_desktop_and_mobile(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.dict(
                os.environ,
                {
                    "DATABASE_URL": "",
                    "GEMINI_API_KEY": "",
                    "VERCEL": "",
                    "FINCOACH_SQLITE": str(Path(tmp) / "ui.sqlite"),
                },
            ),
            sync_playwright() as pw,
        ):
            server = make_server("127.0.0.1", 0, app, threaded=True)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            self.addCleanup(server.server_close)
            self.addCleanup(server.shutdown)
            local = next(
                (
                    str(p)
                    for p in (
                        Path("C:/Program Files/Google/Chrome/Application/chrome.exe"),
                        Path(
                            "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
                        ),
                    )
                    if p.exists()
                ),
                None,
            )
            browser = pw.chromium.launch(
                executable_path=os.getenv("BROWSER_BIN")
                or local
                or shutil.which("chromium")
            )
            for width in (1440, 390):
                context = browser.new_context(viewport={"width": width, "height": 850})
                page = context.new_page()
                errors = []
                page.on("pageerror", lambda err, sink=errors: sink.append(str(err)))
                page.goto(f"http://127.0.0.1:{server.server_port}/")
                expect(page.locator("#mode")).to_have_text("展示模式")
                page.get_by_role("link", name="開始學習 →").click()
                scenario_counts = {
                    "budget": 2,
                    "compound": 2,
                    "stock": 2,
                    "etf": 2,
                    "risk": 1,
                    "sources": 2,
                }
                for course_id, diagram_text, destination, activity in (
                    ("budget", "30,000 元", "#lab/budget", "budget"),
                    (
                        "compound",
                        "單利與複利成長示意",
                        "#lab/compound",
                        "compound",
                    ),
                    ("stock", "虧損 100 元", "#lab/return", "return"),
                    ("etf", "共同持股曝險", "#lab/allocation", "allocation"),
                    ("risk", "期望報酬 5%", "#lab/risk", "risk"),
                    ("sources", "查看原始數據", "#lab/check", "check"),
                ):
                    page.goto(
                        f"http://127.0.0.1:{server.server_port}/#courses/{course_id}"
                    )
                    expect(page.locator(".scenario-practice")).to_have_count(
                        scenario_counts[course_id]
                    )
                    diagram = page.locator(".lesson-visual")
                    expect(diagram).to_be_visible()
                    expect(diagram).to_have_attribute(
                        "data-lesson-diagram", course_id
                    )
                    expect(diagram).to_contain_text(diagram_text)
                    action = diagram.locator(".diagram-action a")
                    expect(action).to_have_attribute("href", destination)
                    self.assertLessEqual(
                        diagram.evaluate("(element) => element.scrollWidth"),
                        diagram.evaluate("(element) => element.clientWidth"),
                    )
                    if course_id == "compound":
                        leftmost_label = diagram.locator(".chart text").evaluate_all(
                            "(nodes) => Math.min(...nodes.map((node) => node.getBBox().x))"
                        )
                        self.assertGreaterEqual(leftmost_label, 0)
                    action.click()
                    if activity == "check":
                        expect(page.locator("#hallucinationForm")).to_be_visible()
                    else:
                        widget = page.locator(f'[data-widget="{activity}"]')
                        expect(widget).to_be_visible()
                        if activity == "budget":
                            page.get_by_label("突發支出（元）").fill("6000")
                            expect(widget.locator(".metric")).to_contain_text(
                                "收支缺口 1,000 元"
                            )
                        if activity == "risk":
                            expect(widget.locator(".metric")).to_contain_text(
                                "加權期望金額 10,500 元"
                            )
                            page.get_by_label("情境 A 機率（%）").fill("25")
                            expect(widget.locator(".metric")).to_contain_text(
                                "加權期望金額 9,750 元"
                            )
                page.goto(
                    f"http://127.0.0.1:{server.server_port}/#courses/compound"
                )
                expect(page.locator(".unit-breadcrumb")).to_contain_text("學習中心")
                expect(page.locator(".unit-breadcrumb")).to_contain_text(
                    "複利與時間價值"
                )
                self.assertLess(
                    page.locator("main").inner_text().index("單元測驗"),
                    page.locator("main").inner_text().index("進入 AI 互動教室"),
                )
                practice = page.locator(".scenario-practice").first
                expect(practice).to_be_visible()
                expect(practice).to_contain_text("阿瑋存入 10,000 元")
                practice.get_by_label(
                    "用 10,500 元乘上第二年的 2%。", exact=True
                ).check()
                practice.get_by_label("決策理由（必填）").fill("用10500元乘以2%得到210元。")
                practice.get_by_label("信心程度").select_option("3")
                practice.get_by_role("button", name="確認我的選擇").click()
                expect(practice.locator(".scenario-result")).to_contain_text(
                    "第二年利息是 210 元"
                )
                expect(practice.get_by_role("heading", name="第一輪推理證據")).to_be_visible()
                expect(practice.get_by_role("region", name="第一輪推理證據")).to_be_focused()
                expect(practice.locator(".scenario-retry-condition")).to_contain_text(
                    "第二年利率改為 4%"
                )
                practice.get_by_label(
                    "用 10,500 元乘上第二年的 4%，得到 420 元。", exact=True
                ).check()
                practice.get_by_label("維持或改變決策的理由").fill("用10500元乘以4%得到420元。")
                practice.get_by_role("button", name="確認我的選擇").click()
                expect(practice.get_by_text("兩輪理由比較", exact=True)).to_be_visible()
                expect(practice.locator(".scenario-result").last).to_contain_text(
                    "計算出 420 元"
                )
                page.reload()
                expect(practice).to_contain_text("重新挑戰")
                practice.get_by_role(
                    "button", name="重新挑戰"
                ).click()
                expect(practice).to_contain_text(
                    "第二年利率降到 2%"
                )
                practice.get_by_label(
                    "用 10,500 元乘上第二年的 2%。", exact=True
                ).check()
                practice.get_by_label("決策理由（必填）").fill("本金和利率都要核對。")
                practice.get_by_role(
                    "button", name="確認我的選擇"
                ).click()
                practice.get_by_label(
                    "用 10,500 元乘上第二年的 4%，得到 420 元。", exact=True
                ).check()
                practice.get_by_label("維持或改變決策的理由").fill("改用這期的利率。")
                practice.get_by_role(
                    "button", name="確認我的選擇"
                ).click()
                expect(practice).to_contain_text(
                    "接著完成單元測驗"
                )
                practice.get_by_role(
                    "button", name="接著完成單元測驗"
                ).click()
                expect(page.locator("#unit-quiz")).to_be_focused()
                expect(page.locator("#unit-quiz")).to_be_in_viewport()
                page.locator('a[href="#room/compound"]').click()
                expect(page.locator(".room-chat")).to_have_count(1)
                expect(page.get_by_role("link", name="前往單元測驗")).to_have_count(0)
                expect(page.locator(".room")).not_to_contain_text("本回合教材來源")
                expect(page.locator(".room")).not_to_contain_text(
                    "本回合尚無上傳教材引用"
                )
                expect(page.locator(".room-chat")).not_to_have_attribute("open", "")
                page.locator(".room-chat > summary").click()
                page.get_by_label("你的想法").fill("每年都一樣")
                page.get_by_role("button", name="送出", exact=True).click()
                expect(page.locator(".bubble").last).to_contain_text("第二年開始")
                expect(page.locator(".room-chat")).to_have_attribute("open", "")
                expect(page.locator(".scenario-practice")).to_have_count(0)
                self.assertEqual(
                    page.locator(".chat").evaluate(
                        "(element) => getComputedStyle(element).overflowY"
                    ),
                    "visible",
                )
                page.get_by_role("button", name="請使用圖表說明").click()
                expect(page.locator(".room [data-widget]")).to_be_visible()
                expect(page.locator(".room [data-widget]")).to_be_in_viewport()
                expect(page.locator(".room .chart-display")).to_contain_text(
                    "變化趨勢圖"
                )
                expect(page.locator(".room .chart-legend")).to_contain_text("單利")
                expect(page.locator(".room .chart-legend")).to_contain_text("複利")
                self.assertEqual(
                    page.locator(".room [data-widget]").evaluate(
                        "(element) => getComputedStyle(element.closest('details.panel')).gridColumnEnd"
                    ),
                    "-1",
                )
                course_panel = page.locator(".room > details.panel").first
                if not course_panel.evaluate("(element) => element.open"):
                    course_panel.locator("summary").first.click()
                page.get_by_label("學習主題").select_option("risk")
                page.get_by_role("button", name="請使用圖表說明").click()
                expect(page.locator('.room [data-widget="risk"] .bar-chart')).to_be_visible()
                expect(page.locator('.room [data-widget="risk"] .bar-chart')).to_contain_text(
                    "情境 A"
                )
                expect(page.locator('.room [data-widget="risk"] .bar-chart')).to_contain_text(
                    "機率"
                )
                if not course_panel.evaluate("(element) => element.open"):
                    course_panel.locator("summary").first.click()
                page.get_by_label("學習主題").select_option("budget")
                page.get_by_role("button", name="請使用圖表說明").click()
                expect(page.locator('.room [data-widget="budget"] .bar-chart')).to_be_visible()
                expect(page.locator('.room [data-widget="budget"] .bar-chart')).to_contain_text(
                    "月收入"
                )
                page.locator('nav a[href="#library"]').click()
                expect(
                    page.get_by_role("heading", name="教材知識庫", exact=True)
                ).to_be_visible()
                expect(
                    page.get_by_role("heading", name="內建教材")
                ).to_be_visible()
                expect(
                    page.get_by_role("heading", name="我的上傳教材")
                ).to_be_visible()
                expect(
                    page.get_by_role("heading", name="六個單元教材")
                ).to_be_visible()
                for course in (
                    "理財基礎",
                    "複利與時間價值",
                    "股票基礎",
                    "ETF 與基金",
                    "風險與報酬",
                    "金融資訊判讀",
                ):
                    expect(
                        page.locator(".material-item").filter(has_text=course)
                    ).to_be_visible()
                expect(page.locator(".material-item")).to_have_count(6)
                page.locator(".material-item > summary").first.click()
                expect(page.locator("main")).to_contain_text(
                    "扣除全部支出後才是可安排的結餘"
                )
                expect(page.locator(".library-vocabulary").first).to_contain_text(
                    "現金流"
                )
                expect(page.locator(".library-vocabulary").first).to_contain_text(
                    "結餘"
                )
                expect(page.locator(".library-vocabulary").first).to_contain_text(
                    "Cash flow"
                )
                budget_formulas = page.locator(".library-formulas").first
                expect(budget_formulas).to_contain_text("可安排結餘")
                expect(budget_formulas).to_contain_text("計算例子")
                expect(budget_formulas).to_contain_text("固定支出")
                expect(page.locator("main")).not_to_contain_text(
                    "突發支出：機車臨時修繕"
                )
                expect(page.locator(".material-content a")).to_have_count(0)
                budget_activities = page.locator(".material-item").first.locator(
                    ".library-activity"
                )
                expect(budget_activities).to_have_count(2)
                budget_activities.first.locator(":scope > summary").click()
                expect(budget_activities.first.locator(".material-diagram")).to_contain_text(
                    "結餘 10,000"
                )
                budget_activities.first.locator(".library-questions details summary").first.click()
                expect(budget_activities.first.locator(".library-questions")).to_contain_text(
                    "10,000"
                )
                compound = page.locator(".material-item").nth(1)
                compound.locator(":scope > summary").click()
                compound.locator(".library-activity > summary").first.click()
                expect(compound.locator(".material-line-chart")).to_be_visible()
                self.assertIn(
                    "16,288.95",
                    compound.locator(".material-line-chart").get_attribute("aria-label"),
                )
                etf = page.locator(".material-item").nth(3)
                etf.locator(":scope > summary").click()
                etf.locator(".library-activity > summary").first.click()
                expect(etf.locator(".material-table")).to_contain_text("A 半導體")
                risk = page.locator(".material-item").nth(4)
                risk.locator(":scope > summary").click()
                risk.locator(".library-activity > summary").nth(1).click()
                expect(risk.locator(".material-bar-chart")).to_be_visible()
                page.locator("#upload").set_input_files(
                    {
                        "name": "note.txt",
                        "mimeType": "text/plain",
                        "buffer": "實際教材：利息再投入。".encode(),
                    }
                )
                expect(page.locator("main")).to_contain_text("已解析")
                expect(
                    page.get_by_role("heading", name="已上傳教材 1 份")
                ).to_be_visible()
                expect(page.locator(".uploaded-card")).to_contain_text("note.txt")
                page.get_by_role("button", name="開始教材引導").click()
                expect(page.get_by_role("heading", name="AI 互動教室")).to_be_visible()
                expect(page.locator(".bubble").last).to_contain_text("note.txt")
                expect(page.locator(".bubble").last).to_contain_text("第 1 段")
                started_bubbles = page.locator(".bubble").count()
                page.locator('nav a[href="#library"]').click()
                page.get_by_role("button", name="繼續教材引導").click()
                expect(page.locator(".bubble")).to_have_count(started_bubbles)
                page.locator('nav a[href="#library"]').click()
                page.get_by_role("button", name="帶入教室").click()
                room_chat = page.locator(".room-chat")
                expect(room_chat).to_have_count(1)
                if not room_chat.evaluate("(element) => element.open"):
                    page.locator(".room-chat > summary").click()
                page.get_by_label("你的想法").fill("教材中的利息再投入")
                page.get_by_role("button", name="送出", exact=True).click()
                expect(page.locator(".bubble").last).to_contain_text("第 1 段")
                page.get_by_label("你的想法").fill("我該買哪一支股票？")
                page.get_by_role("button", name="送出", exact=True).click()
                expect(page.locator(".guardrail").last).to_contain_text("個人化")
                page.locator('nav a[href="#lab"]').click()
                expect(
                    page.get_by_role("heading", name="互動實驗室", exact=True)
                ).to_be_visible()
                page.get_by_label("本金（元）").fill("20000")
                expect(page.locator(".metric")).to_contain_text("32,577.89")
                page.locator('nav a[href="#courses"]').click()
                page.locator('a[href="#courses/stock"]').click()
                page.get_by_text("開始單元測驗").click()
                for answer in (
                    "虧 100 元",
                    "取得公司部分所有權",
                    "以投入成本為分母的報酬率",
                ):
                    page.get_by_label(answer, exact=True).check()
                page.get_by_role("button", name="交卷").click()
                expect(page.locator("main")).to_contain_text("3 / 3 題正確")
                next_step = page.locator("#learning-next-step")
                expect(next_step).to_contain_text("全數答對")
                expect(next_step.locator('a[href="#courses/etf"]')).to_be_visible()
                page.locator('nav a[href="#courses"]').click()
                page.locator('a[href="#courses/budget"]').click()
                page.get_by_text("開始單元測驗").click()
                page.get_by_label("5,000 元", exact=True).check()
                page.get_by_label("可即時動用的預備金", exact=True).check()
                page.get_by_label(
                    "機車修繕是否急迫，以及付款期限", exact=True
                ).check()
                page.get_by_role("button", name="交卷").click()
                expect(page.locator("main")).to_contain_text("2 / 3 題正確")
                wrong = page.locator("#unit-review details[open]")
                expect(wrong).to_have_count(1)
                expect(wrong).to_contain_text("待複習")
                next_step = page.locator("#learning-next-step")
                next_step.get_by_role("button", name="前往複習錯題").click()
                expect(page.locator("#unit-review")).to_be_focused()
                next_step.get_by_role("button", name="重新挑戰測驗").click()
                expect(page.locator("#unit-quiz")).to_be_focused()
                page.locator('nav a[href="#history"]').click()
                page.reload()
                expect(page.locator("main")).to_contain_text("3 / 3 題正確")
                archive = page.locator("details").filter(has_text="用10500元乘以4%得到420元。").first
                archive.locator("summary").first.click()
                expect(archive.get_by_text("兩輪理由比較", exact=True)).to_be_visible()
                page.get_by_text("依紀錄產生回饋").click()
                expect(page.locator("main")).to_contain_text("答對 2/3")
                for key in (
                    "home",
                    "courses",
                    "room",
                    "library",
                    "lab",
                    "history",
                    "about",
                ):
                    page.locator(f'nav a[href="#{key}"]').click()
                    self.assertTrue(
                        page.evaluate(
                            "document.documentElement.scrollWidth <= window.innerWidth"
                        ),
                        key,
                    )
                expect(page.locator("main")).to_contain_text("Skill 執行紀錄")
                expect(page.get_by_role("heading", name="金融決策推理與反思 · Financial Decision Review")).to_be_visible()
                expect(
                    page.get_by_role("heading", name="開發與維運 Skills")
                ).to_be_visible()
                expect(page.get_by_text("Accessibility Engineering")).to_be_visible()
                authors = {
                    "advice-guardrail": "莊維仁",
                    "financial-scenario": "郭雅芳",
                    "budget-cash-flow-coach": "郭雅芳",
                    "finance-hallucination-check": "許安杰",
                    "金融決策推理與反思 · Financial Decision Review": "李科翰",
                }
                for title, author in authors.items():
                    heading = page.get_by_role("heading", name=title, exact=True)
                    expect(heading.locator("..")).to_contain_text(f"開發者：{author}")
                expect(page.get_by_text("李科翰建構 FinCoach AI V1.0")).to_be_visible()
                expect(
                    page.get_by_role("heading", name="unslop", exact=True)
                ).to_be_visible()
                expect(
                    page.get_by_role("link", name="閱讀無障礙聲明與檢查方式")
                ).to_be_visible()
                self.assertFalse(errors, errors)
                context.close()
            browser.close()
