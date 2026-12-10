import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from uuid import uuid4

import requests

from app import COOKIE, app
from coach import decision_review as dr
from coach import store
from coach.common import COURSES, Problem, topic
from coach.registry import Registry, load_skills
from coach.scenarios import SCENARIOS_BY_ID

EXAMPLE = json.loads(
    (dr.DIRECTORY / "examples/two-round-budget.json").read_text("utf8")
)
FIRST, SECOND = EXAMPLE["rounds"]
CASE = SCENARIOS_BY_ID[EXAMPLE["scenarioId"]]


def selected(stage, choice_id):
    options = CASE["practice"]["choices" if stage == "decision" else "retryChoices"]
    return next(c for c in options if c["id"] == choice_id)


class DecisionReview(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(
            os.environ,
            {
                "VERCEL": "",
                "DATABASE_URL": "",
                "GEMINI_API_KEY": "",
                "GEMINI_MODEL": "",
                "FINCOACH_SQLITE": str(Path(tmp.name) / "review.sqlite"),
            },
        )
        env.start()
        self.addCleanup(env.stop)
        self.client = self.session()

    def session(self):
        client = app.test_client()
        self.assertEqual(client.get("/api/state").status_code, 200)
        return client

    def answer(self, data, client=None, request_id=None):
        return (client or self.client).post(
            "/api/scenario/answer",
            json={"course": EXAMPLE["course"], "scenarioId": CASE["id"], **data},
            headers={"X-Request-Id": request_id or uuid4().hex},
        )

    def state(self, client=None):
        return (client or self.client).get("/api/state").get_json()

    def test_registration_owner_and_output_contract(self):
        item = load_skills()[dr.SKILL]
        self.assertEqual((item["agentId"], item["developer"]), ("assessment", "李科翰"))
        log = {"runs": [], "skillRuns": []}
        registry = Registry(log, "local-session")
        with self.assertRaises(ValueError):
            registry.run("tutor", dr.SKILL, "test", lambda: ({}, ""))
        output = dr.demo(
            CASE, "decision", selected("decision", FIRST["choice"]), FIRST["reason"]
        )
        output["comparison"] = None
        output["dimensions"]["risk"]["mark"] = "3"
        with self.assertRaises(Problem):
            registry.run("assessment", dr.SKILL, "test", lambda: (output, ""))
        self.assertEqual(log["skillRuns"][0]["status"], "失敗")

    def test_input_errors_leave_first_round_available(self):
        for invalid in (
            {"reason": None},
            {"reason": " "},
            {"reason": "金" * 1201},
            {"confidence": True},
            {"confidence": 0},
            {"confidence": 6},
            {"confidence": 2.5},
        ):
            with self.subTest(invalid=list(invalid)):
                response = self.answer({**FIRST, **invalid})
                self.assertEqual(response.status_code, 400)
                self.assertIn(
                    "理由" if "reason" in invalid else "信心",
                    response.get_json()["error"],
                )
        self.assertFalse(self.state()["decisionReviews"])
        self.assertEqual(self.answer({**FIRST, "confidence": None}).status_code, 200)

    def test_authored_profiles_cover_current_rounds_and_evidence_is_verbatim(self):
        self.assertEqual(set(dr.PROFILES), set(SCENARIOS_BY_ID))
        for sid, profile in dr.PROFILES.items():
            case = SCENARIOS_BY_ID[sid]
            for stage, key in (("decision", "choices"), ("retry", "retryChoices")):
                with self.subTest(scenario=sid, stage=stage):
                    rule = profile[stage]
                    choice = next(
                        c for c in case["practice"][key] if c["id"] == rule["choice"]
                    )
                    reason = "。".join(
                        filter(
                            None,
                            (
                                rule["data"],
                                profile["risk"],
                                profile["limits"],
                                profile["tradeoff"],
                            ),
                        )
                    )
                    rows = dr.demo(case, stage, choice, reason)["dimensions"]
                    for dim, row in rows.items():
                        self.assertEqual(
                            row["mark"],
                            "na" if dim == "risk" and profile["risk"] is None else "2",
                        )
                        self.assertIn(row["quote"], reason)
                        self.assertTrue(row["basis"] and row["gap"])

    def test_partial_negated_contradictory_and_uncertain_evidence(self):
        choice = selected("decision", FIRST["choice"])

        def rows(reason):
            return dr.demo(CASE, "decision", choice, reason)["dimensions"]

        self.assertEqual(rows("資金有限")["limits"]["mark"], "1")
        self.assertEqual(rows("可能有風險")["data"]["mark"], "0")
        self.assertEqual(rows("拖延修繕可能影響通勤安全？")["risk"]["mark"], "pending")
        for reason in (
            "拖延修繕不可能影響通勤安全。",
            FIRST["reason"] + "但上面的數字和風險說錯了。",
            "先買平板。6000比5000少1000元。",
            "風險！利益！資訊！",
        ):
            self.assertNotIn("2", [r["mark"] for r in rows(reason).values()])
        wrong = next(c for c in CASE["practice"]["choices"] if c != choice)
        self.assertEqual(
            dr.demo(CASE, "decision", wrong, FIRST["reason"])["dimensions"]["tradeoff"][
                "mark"
            ],
            "pending",
        )
        self.assertEqual(
            rows("本月剩餘5000元但修車費需要6000元所以還差1000元")["data"]["mark"], "2"
        )

    def test_independent_budget_wording(self):
        first = "我們這個月能挪出 5,000 元，跟車行的報價比還少 1,000 元。我會先問師傅這台車能不能安全騎去上班，平板等領下次薪水再買。"
        second = "這次薪水扣掉生活費剩 1,000 元，連同手邊的 3,000 元只能付 4,000 元，離報價還差 5,000 元。平板繼續擱著；我會問車行能否先修影響煞車的部分，並先拿到分項估價再答應付款。"
        feedback = []
        for reason, entry in ((first, FIRST), (second, SECOND)):
            result = dr.demo(
                CASE, entry["stage"], selected(entry["stage"], entry["choice"]), reason
            )
            self.assertEqual(result["dimensions"]["data"]["mark"], "2")
            self.assertIn(
                "安全" if entry == FIRST else "煞車",
                result["dimensions"]["risk"]["quote"],
            )
            self.assertNotEqual(result["dimensions"]["limits"]["mark"], "0")
            feedback.append(result["question"])
        self.assertNotEqual(*feedback)
        incorrect = second.replace("5,000 元", "6,000 元")
        self.assertNotEqual(
            dr.demo(CASE, "retry", selected("retry", SECOND["choice"]), incorrect)[
                "dimensions"
            ]["data"]["mark"],
            "2",
        )
        mixed = dr.demo(
            CASE,
            "decision",
            selected("decision", FIRST["choice"]),
            FIRST["reason"] + "但修繕完全沒有風險。",
        )
        self.assertEqual(mixed["dimensions"]["risk"]["mark"], "pending")

    def test_confidence_independent_idempotent_and_sessions_isolated(self):
        other = self.session()
        req = uuid4().hex
        first = self.answer({**FIRST, "confidence": 1}, request_id=req).get_json()
        self.assertEqual(self.answer(FIRST, request_id=req).get_json(), first)
        self.assertEqual(len(first["skillRuns"]), 1)
        self.assertEqual(first["skillRuns"][0]["skillId"], dr.SKILL)
        self.assertNotIn(FIRST["reason"], str(first["skillRuns"]))
        self.assertFalse(self.state(other)["decisionReviews"])
        self.assertFalse(self.state(other)["skillRuns"])
        other_round = self.answer({**FIRST, "confidence": 5}, other).get_json()[
            "decisionReviews"
        ][0]["decision"]
        self.assertEqual(
            other_round["review"], first["decisionReviews"][0]["decision"]["review"]
        )
        self.assertEqual(other_round["confidence"], 5)
        self.answer(SECOND)
        self.assertIsNone(self.state(other)["decisionReviews"][0]["retry"])

    def test_maintaining_priority_compares_reasons_and_survives_reset(self):
        self.answer(FIRST)
        complete = self.answer(SECOND).get_json()
        attempt = complete["decisionReviews"][0]
        self.assertEqual(attempt["retry"]["reason"], SECOND["reason"])
        self.assertEqual(
            attempt["retry"]["review"]["dimensions"]["tradeoff"]["mark"], "2"
        )
        summary = attempt["retry"]["review"]["comparison"]
        self.assertIn("風險辨識由「明確呈現」轉為「未呈現」", summary)
        self.assertIn("資料使用第一輪引用", summary)
        self.assertNotIn("錯誤", summary)
        self.assertEqual(self.state()["decisionReviews"], [attempt])
        self.answer({"stage": "reset"})
        self.assertEqual(self.state()["decisionReviews"], [attempt])
        self.answer(FIRST)
        self.assertEqual(len(self.state()["decisionReviews"]), 2)
        self.assertFalse(self.state()["results"])

    def test_legacy_choice_only_attempt_can_finish(self):
        sid = store.identify(self.client.get_cookie(COOKIE).value)
        rev, state = store.read(sid)
        state.pop("decisionReviews", None)
        topic(state, COURSES[EXAMPLE["course"]])["scenarioChallenges"] = {
            CASE["id"]: {
                "phase": "retry",
                "firstChoice": FIRST["choice"],
                "retryChoice": None,
            }
        }
        store.save(sid, rev, state)
        self.assertFalse(self.state()["decisionReviews"])
        result = self.answer(SECOND).get_json()["decisionReviews"][0]
        self.assertIsNone(result["decision"])
        self.assertIn("沒有可比較", result["retry"]["review"]["comparison"])

    @patch.dict(
        os.environ, {"GEMINI_API_KEY": "test-only", "GEMINI_MODEL": "test-model"}
    )
    @patch("coach.model.requests.post")
    def test_live_adapter_validates_quotes_and_uses_prior_without_confidence(
        self, http
    ):
        def respond(data):
            http.side_effect = None
            http.return_value = Mock(status_code=200)
            http.return_value.json.return_value = {
                "candidates": [{"content": {"parts": [{"text": json.dumps(data)}]}}]
            }

        def model_result(row):
            return dr.demo(
                CASE, row["stage"], selected(row["stage"], row["choice"]), row["reason"]
            )

        invalid = model_result(FIRST)
        invalid["dimensions"]["data"]["quote"] = "捏造的引文"
        respond(invalid)
        key = uuid4().hex
        self.assertEqual(self.answer(FIRST, request_id=key).status_code, 502)
        self.assertFalse(self.state()["decisionReviews"])
        self.assertEqual(self.state()["skillRuns"][-1]["status"], "失敗")
        http.side_effect = requests.Timeout()
        self.assertEqual(self.answer(FIRST, request_id=key).status_code, 504)
        respond(model_result(FIRST))
        self.assertEqual(self.answer(FIRST, request_id=key).status_code, 200)
        respond(model_result(SECOND))
        completed = self.answer(SECOND).get_json()["decisionReviews"][0]
        self.assertEqual(completed["retry"]["mode"], "Live AI")
        payload = http.call_args.kwargs["json"]
        ctx = json.loads(payload["contents"][0]["parts"][0]["text"])
        self.assertEqual(ctx["prior"]["reason"], FIRST["reason"])
        self.assertNotIn("confidence", str(ctx))
        self.assertEqual(ctx["condition"], CASE["practice"]["retryScenario"])
        self.assertIn("不可信資料", payload["systemInstruction"]["parts"][0]["text"])
