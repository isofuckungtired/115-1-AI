import io
import os
import tempfile
import unittest
import uuid
from pathlib import Path
from unittest.mock import Mock, patch

import requests
from PIL import Image
from reportlab.pdfgen import canvas

from app import app
from coach import assessment, store
from coach.common import COURSES, Problem
from coach.registry import OWNERS, load_skills


class Classroom(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = patch.dict(
            os.environ,
            {
                "GEMINI_API_KEY": "",
                "GEMINI_MODEL": "",
                "DATABASE_URL": "",
                "VERCEL": "",
                "FINCOACH_SQLITE": str(Path(self.tmp.name) / "db.sqlite"),
            },
        )
        env.start()
        self.addCleanup(env.stop)
        self.client = app.test_client()
        self.initial = self.client.get("/api/state").get_json()

    def post(self, path, body=None, client=None, ident=None, file=None):
        response = (client or self.client).post(
            "/api/" + path,
            headers={"X-Request-Id": ident or uuid.uuid4().hex},
            **({"data": {"file": file}} if file else {"json": body or {}}),
        )
        if file:
            response.request.environ["wsgi.input"].close()
        return response

    def turn(self, action="reply", text="", course="compound", **extra):
        r = self.post(
            "learn", {"course": course, "action": action, "text": text, **extra}
        )
        self.assertEqual(r.status_code, 200, r.get_json())
        return r.get_json()

    def test_boot_and_schema(self):
        self.assertEqual(self.initial["mode"], "Demo")
        self.assertFalse(self.initial["messages"])
        self.assertEqual(len(self.initial["courses"]), 6)
        self.assertEqual(len(self.initial["libraryMaterials"]), 6)
        self.assertEqual(
            {material["title"] for material in self.initial["libraryMaterials"]},
            {course["title"] for course in self.initial["courses"]},
        )
        self.assertTrue(
            all(
                material["vocabulary"]
                and all(
                    item.get("term")
                    and item.get("english")
                    and item.get("definition")
                    and item.get("example")
                    for item in material["vocabulary"]
                )
                and material["formulas"]
                and all(
                    formula.get("title")
                    and formula.get("expression")
                    and formula.get("symbols")
                    and formula.get("example")
                    and all(
                        symbol.get("symbol") and symbol.get("meaning")
                        for symbol in formula["symbols"]
                    )
                    for formula in material["formulas"]
                )
                and material["materials"]
                and all(item.get("title") and item.get("content") for item in material["materials"])
                for material in self.initial["libraryMaterials"]
            )
        )
        self.assertEqual(
            {m["id"] for m in self.initial["scenarioMaterials"]},
            {
                "emergency-budget",
                "changing-interest",
                "inflation-purchasing-power",
                "overlap-concentration",
                "stock-total-return",
                "source-claim-check",
                "variable-income-budget",
                "early-start-compound",
                "stock-transaction-cost",
                "etf-fee-comparison",
                "ai-source-date-check",
            },
        )
        self.assertEqual(
            {m["courseId"] for m in self.initial["scenarioMaterials"]},
            {c["id"] for c in self.initial["courses"]},
        )
        self.assertEqual(set(load_skills()), set(OWNERS))
        self.assertEqual(
            {skill["id"] for skill in self.initial["devSkills"]},
            {"frontend-ui-engineering", "accessibility-engineering", "unslop"},
        )
        self.assertTrue(
            all(skill["kind"] == "development" for skill in self.initial["devSkills"])
        )
        reference = self.client.get("/references/accessibility.md")
        self.assertEqual(reference.status_code, 200)
        reference.close()
        for c in self.initial["courses"]:
            self.assertTrue(c["question"])
            self.assertTrue(c["explanation"])
            self.assertTrue(c["transfer"])
            self.assertTrue(c["transferExplanation"])
            self.assertNotIn("quiz", c)
        for course in COURSES.values():
            quiz_prompts = [item[0] for item in course["quiz"]]
            self.assertEqual(len(quiz_prompts), 3)
            self.assertNotIn("當月可安排的結餘是多少？", quiz_prompts)
        stale_state = {
            "quizzes": {
                "budget": {
                    "questions": [{"prompt": "當月可安排的結餘是多少？"}],
                }
            }
        }
        assessment.prune_quizzes(stale_state)
        self.assertNotIn("budget", stale_state["quizzes"])
        for material in self.initial["scenarioMaterials"]:
            self.assertTrue(material["facts"])
            self.assertTrue(material["calculations"])
            self.assertTrue(material["transferQuestion"])
            self.assertTrue(material["transferExplanation"])
            self.assertEqual(len(material["practice"]["choices"]), 3)
            self.assertEqual(len(material["practice"]["retryChoices"]), 3)
        token = self.client.get_cookie("fincoach_session")
        self.assertTrue(token.http_only)
        rev, data = store.read(store.identify(token.value))
        self.assertNotIn(token.value, str(data))
        store.save(store.identify(token.value), rev, data)
        with self.assertRaises(Problem):
            store.save(store.identify(token.value), rev, data)

    def test_advice_guardrail_redirects_and_records(self):
        state = self.turn(text="我該買哪一支股票？", course="stock")
        reply = state["messages"][-1]
        self.assertEqual(reply["category"], "風險提醒")
        self.assertEqual(reply["guardrail"]["decision"], "redirect")
        self.assertIn("個人化", reply["guardrail"]["reason"])
        self.assertEqual(reply["guardrail"]["focus"], "成本、集中風險與資料日期")
        runs = [r for r in state["skillRuns"] if r["skillId"] == "advice-guardrail"]
        self.assertEqual(runs[-1]["agentId"], "tutor")
        self.assertEqual(runs[-1]["status"], "完成")
        allowed = self.turn(text="複利是怎麼算的？", course="compound")
        self.assertNotIn("guardrail", allowed["messages"][-1])
        runs = [
            r for r in allowed["skillRuns"] if r["skillId"] == "advice-guardrail"
        ]
        self.assertEqual(runs[-1]["summary"], "允許一般教學回應")
        owners = {s["id"]: s.get("developer") for s in self.initial["skills"]}
        self.assertEqual(owners["advice-guardrail"], "莊維仁")

    def test_adapt_transfer_and_independence(self):
        state = self.turn("start")
        self.assertEqual(
            {r["agentId"] for r in state["runs"]}, {"orchestrator", "tutor"}
        )
        for level in (1, 2, 3):
            state = self.turn(text="每年都一樣")
            self.assertEqual(state["topics"]["compound"]["level"], level)
        self.assertEqual(state["topics"]["compound"]["tool"], "compound")
        state = self.turn(text="因為利息再投入，所以次年的本金增加")
        self.assertEqual(state["topics"]["compound"]["level"], 5)
        copied = state["messages"][-1]["text"]
        state = self.turn(text=copied)
        self.assertFalse(state["topics"]["compound"]["passedTransfer"])
        self.assertEqual(self.turn("full")["topics"]["compound"]["level"], 4)
        first = self.turn(text="沒學過", course="stock")
        self.assertEqual(first["topics"]["stock"]["level"], 4)
        self.turn(text="先計算價差再加上股利", course="stock")
        final = self.turn(text="收益是來自價差，賣出時多收到五元", course="stock")
        self.assertTrue(final["topics"]["stock"]["passedTransfer"])
        self.assertTrue(final["topics"]["stock"]["evidence"][-1]["independent"])
        self.assertEqual(self.turn("hint")["topics"]["compound"]["hints"], 1)

    def test_skill_runs_and_assessment(self):
        for action in ("case", "visual", "rephrase", "think"):
            self.turn(action)
        self.turn("start", course="budget")
        self.turn(text="配息一定賺", course="stock")
        doc = self.post(
            "material", file=(io.BytesIO("複利的利息再投入".encode()), "利息.txt")
        ).get_json()["documents"][0]
        state = self.turn(text="請查教材的再投入", documentId=doc["id"])
        for cid in ("compound", "stock", "budget", "risk", "etf", "sources"):
            quiz = self.post("quiz/start", {"course": cid}).get_json()["quizzes"][cid]
            answers = [
                q["options"].index(src[1][src[2]])
                for q, src in zip(quiz["questions"], COURSES[cid]["quiz"])
            ]
            body = {"course": cid, "quizId": quiz["id"], "answers": answers}
            self.assertEqual(
                self.post("quiz/submit", {**body, "answers": []}).status_code, 400
            )
            state = self.post("quiz/submit", body).get_json()
            self.assertEqual(state["results"][-1]["score"], len(answers))
            self.assertEqual(self.post("quiz/submit", body).status_code, 409)
        state = self.post("feedback").get_json()
        state = self.post("retention/plan").get_json()
        self.assertTrue(state["feedback"])
        state = self.post(
            "hallucination-check",
            {"text": "年化配息率 8% 且穩賺不賠"},
        ).get_json()
        state = self.post(
            "scenario/answer",
            {
                "course": "compound",
                "scenarioId": "changing-interest",
                "stage": "decision",
                "choice": "new-balance-new-rate",
                "reason": "我會先核對計息期間。",
            },
        ).get_json()
        self.assertEqual({r["skillId"] for r in state["skillRuns"]}, set(OWNERS))
        for run in state["skillRuns"]:
            self.assertEqual(OWNERS[run["skillId"]], run["agentId"])
            self.assertTrue(run["summary"])
            self.assertIn("durationMs", run)
        self.assertEqual(
            self.client.get("/api/state").get_json()["results"], state["results"]
        )

    def test_budget_skill_guides_live_tutoring(self):
        with (
            patch("coach.teaching.model.live", return_value=True),
            patch(
                "coach.teaching.model.generate",
                return_value={"text": "先列出月收入和支出。你想先從哪一項開始？"},
            ) as generate,
        ):
            state = self.turn("start", course="budget")

        skill_runs = [
            run
            for run in state["skillRuns"]
            if run["skillId"] == "budget-cash-flow-coach"
        ]
        self.assertEqual(len(skill_runs), 1)
        self.assertEqual(skill_runs[0]["agentId"], "tutor")
        self.assertEqual(skill_runs[0]["status"], "完成")
        self.assertIn("收入－全部支出＝結餘", generate.call_args.args[1])
        self.assertIn("不索取姓名、帳號、卡號、密碼", generate.call_args.args[1])

    def test_scenario_skill_guides_inflation_case_and_transfer(self):
        with (
            patch("coach.teaching.model.live", return_value=True),
            patch(
                "coach.teaching.model.generate",
                return_value={"text": "比較存款利率和物價變化。你會如何判斷購買力？"},
            ) as generate,
        ):
            state = self.turn("case", course="risk")

        scenario_run = next(
            run
            for run in state["skillRuns"]
            if run["skillId"] == "financial-scenario"
        )
        self.assertEqual(scenario_run["agentId"], "tutor")
        self.assertEqual(scenario_run["status"], "完成")
        instruction = generate.call_args.args[1]
        context = generate.call_args.args[2]
        self.assertIn("改變一個關鍵條件提出遷移題", instruction)
        self.assertIn("10,000 元", context["draft"])
        self.assertIn("利率 2%", context["draft"])
        self.assertIn("用品", context["question"])
        self.assertIn("名目利率", context["explanation"])
        self.assertEqual(context["scenarioMaterial"]["courseId"], "risk")
        self.assertIn("實質報酬", " ".join(context["scenarioMaterial"]["calculations"]))

    def test_scenario_challenge_branches_and_requires_retry(self):
        practice = next(
            item
            for item in self.initial["scenarioMaterials"]
            if item["courseId"] == "compound"
        )
        base = {"course": "compound", "scenarioId": practice["id"], "reason": "我先比較本輪利率與本金。"}
        self.assertEqual(
            self.post(
                "scenario/answer",
                {**base, "stage": "retry", "choice": "retry-current-rate"},
            ).status_code,
            409,
        )

        first = self.post(
            "scenario/answer",
            {**base, "stage": "decision", "choice": "new-balance-new-rate"},
        )
        self.assertEqual(first.status_code, 200, first.get_json())
        state = self.client.get("/api/state").get_json()
        attempt = state["topics"]["compound"]["scenarioChallenges"][practice["id"]]
        self.assertEqual(attempt["phase"], "retry")
        self.assertEqual(attempt["firstChoice"], "new-balance-new-rate")

        self.assertEqual(
            self.post(
                "scenario/answer",
                {**base, "stage": "decision", "choice": "old-balance-new-rate"},
            ).status_code,
            409,
        )
        second = self.post(
            "scenario/answer",
            {**base, "stage": "retry", "choice": "retry-current-rate"},
        )
        self.assertEqual(second.status_code, 200, second.get_json())
        attempt = second.get_json()["topics"]["compound"]["scenarioChallenges"][
            practice["id"]
        ]
        self.assertEqual(attempt["phase"], "complete")
        self.assertEqual(attempt["retryChoice"], "retry-current-rate")

        reset = self.post(
            "scenario/answer", {**base, "stage": "reset"}
        ).get_json()
        self.assertNotIn(
            practice["id"],
            reset["topics"]["compound"]["scenarioChallenges"],
        )

    def test_additional_scenarios_are_tracked_by_scenario_id(self):
        cases = (
            ("variable-income-budget", "budget", "check-low-month"),
            ("early-start-compound", "compound", "compare-time"),
            ("stock-transaction-cost", "stock", "include-both-fees"),
            ("etf-fee-comparison", "etf", "estimate-and-compare"),
            ("ai-source-date-check", "sources", "check-date-and-definition"),
        )
        for scenario_id, course_id, choice in cases:
            response = self.post(
                "scenario/answer",
                {
                    "course": course_id,
                    "scenarioId": scenario_id,
                    "reason": "我先核對題目提供的數字。",
                    "stage": "decision",
                    "choice": choice,
                },
            )
            self.assertEqual(response.status_code, 200, response.get_json())
            attempt = response.get_json()["topics"][course_id][
                "scenarioChallenges"
            ][scenario_id]
            self.assertEqual(attempt["phase"], "retry")

        finished = self.post(
            "scenario/answer",
            {
                "course": "etf",
                "scenarioId": "etf-fee-comparison",
                "reason": "我要依新的本金估費用。",
                "stage": "retry",
                "choice": "retry-calculate-amount",
            },
        )
        self.assertEqual(finished.status_code, 200, finished.get_json())
        self.assertEqual(
            finished.get_json()["topics"]["etf"]["scenarioChallenges"][
                "etf-fee-comparison"
            ]["phase"],
            "complete",
        )

    def test_feedback_includes_misconception_rationale_and_transfer(self):
        self.turn(text="配息一定賺", course="stock")
        quiz = self.post("quiz/start", {"course": "stock"}).get_json()["quizzes"][
            "stock"
        ]
        answers = []
        for question, source in zip(quiz["questions"], COURSES["stock"]["quiz"]):
            wrong = next(i for i in range(len(source[1])) if i != source[2])
            answers.append(question["options"].index(source[1][wrong]))
        self.post(
            "quiz/submit",
            {"course": "stock", "quizId": quiz["id"], "answers": answers},
        )

        feedback = self.post("feedback").get_json()["feedback"]
        first_question = COURSES["stock"]["quiz"][0]
        self.assertIn(first_question[3], feedback)
        self.assertIn(COURSES["stock"]["hint"], feedback)
        self.assertIn(COURSES["stock"]["misconception"], feedback)
        self.assertIn(COURSES["stock"]["transfer"], feedback)

    def test_material_isolation_and_citations(self):
        other = app.test_client()
        other.get("/api/state")
        csv = '項目,內容\n利息,"滾入本金,按年計息"'
        doc = self.post(
            "material", file=(io.BytesIO(csv.encode()), "教學.csv")
        ).get_json()["documents"][0]
        did = doc["id"]
        chunks = self.client.get("/api/material/" + did).get_json()["chunks"]
        state = self.turn(text="教材中的按年計息", documentId=did)
        self.assertEqual(state["messages"][-1]["sources"][0], chunks[1])
        empty = self.turn(text="zzzzzz", documentId=did, askMaterial=True)
        self.assertEqual(empty["messages"][-1]["category"], "資訊不足")
        self.assertEqual(other.get("/api/material/" + did).status_code, 404)
        self.assertFalse(other.get("/api/state").get_json()["messages"])
        self.assertEqual(
            self.post("material/delete", {"documentId": did}, client=other).status_code,
            404,
        )
        state = self.post("material/topic", {"documentId": did}).get_json()
        self.assertIn("doc-" + did, [c["id"] for c in state["courses"]])
        state = self.post("material/delete", {"documentId": did}).get_json()
        self.assertFalse(state["documents"])
        self.assertFalse(state["messages"][1]["sources"])

    def test_material_topic_start_retrieves_from_note_content(self):
        doc = self.post(
            "material",
            file=(io.BytesIO("實際教材：利息再投入。".encode()), "note.txt"),
        ).get_json()["documents"][0]
        self.post("material/topic", {"documentId": doc["id"]})

        state = self.turn(
            "start",
            course="doc-" + doc["id"],
            documentId=doc["id"],
            askMaterial=True,
        )

        self.assertEqual(state["messages"][-1]["sources"][0]["documentId"], doc["id"])
        self.assertIn("利息再投入", state["messages"][-1]["sources"][0]["text"])

    def test_visual_request_and_quota(self):
        state = self.turn(text="請用圖表說明通膨對購買力的影響")
        self.assertEqual(state["topics"]["compound"]["tool"], "inflation")
        self.assertEqual(state["topics"]["compound"]["attempts"], 0)
        sid = store.identify(self.client.get_cookie("fincoach_session").value)
        with patch("coach.store.time.time", return_value=3601):
            for _ in range(40):
                store.reserve_call(sid)
            with self.assertRaises(Problem) as limited:
                store.reserve_call(sid)
            self.assertEqual(limited.exception.status, 429)

    def test_live_retrieval_verifies_source_ids(self):
        doc = self.post(
            "material", file=(io.BytesIO("複利：利息再投入。".encode()), "learning.txt")
        ).get_json()["documents"][0]
        did = doc["id"]
        hits = self.client.get("/api/material/" + did).get_json()["chunks"]
        with (
            patch.dict(
                os.environ, {"GEMINI_API_KEY": "test-secret", "GEMINI_MODEL": "fake"}
            ),
            patch("coach.model.requests.post") as mock,
        ):
            import json

            def answer(chunk_id):
                return self.model_response(
                    json.dumps(
                        {
                            "text": "原文提到利息再投入。下一期的本金會是多少？",
                            "sourceIds": [chunk_id],
                        }
                    )
                )

            mock.return_value = answer(hits[0]["chunkId"])
            reply = self.turn(text="教材複利", documentId=did)["messages"][-1]
            self.assertEqual(reply["sources"], hits)
            mock.return_value = answer("unretrieved")
            bad = self.post(
                "learn", {"course": "compound", "text": "教材複利", "documentId": did}
            )
            self.assertEqual(bad.status_code, 502)

    def test_pdf_and_images(self):
        for scanned in [False, True]:
            buf = io.BytesIO()
            pdf = canvas.Canvas(buf)
            if scanned:
                pdf.rect(10, 10, 25, 25)
            else:
                pdf.drawString(50, 600, "Principal and interest.")
                pdf.showPage()
                pdf.drawString(50, 600, "Reinvestment.")
            pdf.save()
            buf.seek(0)
            response = self.post("material", file=(buf, "book.pdf"))
            if scanned:
                self.assertEqual(response.status_code, 422)
                self.assertIn("OCR", response.get_json()["error"])
            else:
                did = response.get_json()["documents"][0]["id"]
                chunk = self.client.get("/api/material/" + did).get_json()["chunks"][1]
                self.assertEqual(chunk["location"], "第 2 頁")
                self.assertIn("Reinvestment", chunk["text"])
        for fmt, ext in [("JPEG", "jpg"), ("PNG", "png")]:
            buf = io.BytesIO()
            Image.new("RGB", (12, 12)).save(buf, format=fmt)
            blob = buf.getvalue()
            self.assertEqual(
                self.post("material", file=(io.BytesIO(blob), "x." + ext)).status_code,
                422,
            )
            with (
                patch.dict(
                    os.environ, {"GEMINI_API_KEY": "synthetic", "GEMINI_MODEL": "test"}
                ),
                patch("coach.model.requests.post") as mock,
            ):
                mock.return_value = self.model_response(
                    '{"description":"圖中有兩條模擬曲線。"}'
                )
                doc = self.post(
                    "material", file=(io.BytesIO(blob), "x." + ext)
                ).get_json()["documents"][-1]
                self.assertIn("模擬曲線", doc["preview"])
                parts = mock.call_args.kwargs["json"]["contents"][0]["parts"]
                self.assertTrue(parts[1]["inlineData"]["data"])
        self.assertEqual(
            self.post("material", file=(io.BytesIO(b"bad image"), "x.png")).status_code,
            422,
        )
        self.assertEqual(
            self.post(
                "material", file=(io.BytesIO(b"a" * (3 * 1024 * 1024 + 1)), "x.txt")
            ).status_code,
            413,
        )

    @staticmethod
    def model_response(text, status=200):
        reply = Mock(status_code=status)
        reply.json.return_value = {
            "candidates": [{"content": {"parts": [{"text": text}]}}]
        }
        return reply

    def test_live_contract_errors_and_failed_logs(self):
        with (
            patch.dict(
                os.environ,
                {"GEMINI_API_KEY": "test-secret-only", "GEMINI_MODEL": "fake-model"},
            ),
            patch("coach.model.requests.post") as mock,
        ):
            mock.return_value = self.model_response(
                '{"text":"先算第二年的本金，好嗎？"}'
            )
            state = self.turn("start")
            self.assertEqual(state["mode"], "Live AI")
            self.assertNotIn("test-secret-only", str(state))
            self.assertEqual(mock.call_count, 1)
            for status, body, want in [
                (429, "", 429),
                (403, "", 502),
                (200, '{"wrong":0}', 502),
            ]:
                mock.return_value = self.model_response(body, status)
                self.assertEqual(
                    self.post(
                        "learn", {"course": "compound", "action": "full"}
                    ).status_code,
                    want,
                )
            mock.side_effect = requests.Timeout
            self.assertEqual(
                self.post(
                    "learn", {"course": "compound", "action": "full"}
                ).status_code,
                504,
            )
            final = self.client.get("/api/state").get_json()
            self.assertEqual(len(final["messages"]), 2)
            self.assertEqual(final["skillRuns"][-1]["status"], "失敗")
            self.assertEqual(final["topics"]["compound"]["level"], 0)

    def test_retries_financial_guard_and_time(self):
        ident = uuid.uuid4().hex
        for _ in range(2):
            reply = self.post(
                "learn",
                {"course": "stock", "text": "現在該買哪一檔股票？"},
                ident=ident,
            )
        state = reply.get_json()
        self.assertEqual(len(state["messages"]), 2)
        self.assertIn("即時報價", state["messages"][-1]["text"])
        with patch("app.time.time", side_effect=[1000, 1020, 1400]):
            self.post("activity", {"kind": "enter"})
            self.post("activity", {"kind": "pulse"})
            state = self.post("activity", {"kind": "pulse"}).get_json()
        self.assertEqual(state["seconds"], 20)
        for tool in ("budget", "check"):
            state = self.post(
                "activity", {"kind": "lab", "tool": tool}
            ).get_json()
            self.assertEqual(state["events"][-1]["detail"], tool)
        self.assertEqual(
            self.client.post(
                "/api/learn", headers={"Origin": "https://other.invalid"}
            ).status_code,
            403,
        )
    def test_learning_retention_plan(self):
        empty = self.post("retention/plan")
        self.assertEqual(empty.status_code, 400)

        quiz = self.post("quiz/start", {"course": "compound"}).get_json()["quizzes"]["compound"]
        answers = [
            (src[2] + 1) % len(question["options"])
            for question, src in zip(
                quiz["questions"], COURSES["compound"]["quiz"]
            )
        ]
        state = self.post(
            "quiz/submit",
            {"course": "compound", "quizId": quiz["id"], "answers": answers},
        ).get_json()

        state = self.post("retention/plan").get_json()
        plan = state["retentionPlans"][-1]
        self.assertTrue(plan["weakConcept"])
        self.assertTrue(plan["reviewGoal"])
        self.assertTrue(plan["prompt"])
        self.assertRegex(plan["nextReviewAt"], r"^\d{4}-\d{2}-\d{2}$")
        run = state["skillRuns"][-1]
        self.assertEqual(run["skillId"], "learning-retention-coach")
        self.assertEqual(run["agentId"], "assessment")
        self.assertEqual(run["status"], "完成")

        with patch(
            "app.retention.plan",
            return_value=({"weakConcept": ""}, "invalid"),
        ):
            invalid = self.post("retention/plan")
            self.assertEqual(invalid.status_code, 502)
            after = self.client.get("/api/state").get_json()
            self.assertEqual(after["skillRuns"][-1]["status"], "失敗")

    def test_finance_hallucination_check(self):
        res = self.post(
            "hallucination-check",
            {"text": "這檔高股息 ETF 穩賺不賠、年化 12%，趕快買進！"},
        )
        self.assertEqual(res.status_code, 200, res.get_json())
        data = res.get_json()
        latest = data["results"][-1]
        self.assertEqual(latest["result"]["riskLevel"], "high")
        self.assertGreater(len(latest["result"]["flags"]), 0)
        run = data["skillRuns"][-1]
        self.assertEqual(run["skillId"], "finance-hallucination-check")
        self.assertEqual(run["agentId"], "knowledge")
        self.assertEqual(run["status"], "完成")

        bad = self.post("hallucination-check", {"text": "   "})
        self.assertEqual(bad.status_code, 400)

        with patch(
            "app.hallucination.analyze_claim",
            return_value=({"riskLevel": "high"}, "invalid"),
        ):
            invalid_out = self.post(
                "hallucination-check", {"text": "保證獲利 10%"}
            )
            self.assertEqual(invalid_out.status_code, 502)
            after = self.client.get("/api/state").get_json()
            self.assertEqual(after["skillRuns"][-1]["status"], "失敗")


if __name__ == "__main__":
    unittest.main()
