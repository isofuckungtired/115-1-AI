from datetime import datetime, timedelta

from . import model
from .common import COURSES, Problem
from .registry import SKILLS


def plan(state, sid):
    wrong = None
    wrong_result = None
    for result in reversed(state["results"]):
        wrong = next(
            (
                item
                for item in reversed(result.get("review", []))
                if item.get("selected") != item.get("correct")
            ),
            None,
        )
        if wrong:
            wrong_result = result
            break

    misconceptions = [
        misconception
        for topic in state["topics"].values()
        for misconception in topic.get("misconceptions", [])
    ]
    if not wrong and not misconceptions:
        raise Problem("完成一次作答或測驗後才能安排複習。")

    if wrong:
        course = COURSES.get(wrong_result["course"])
        weak = wrong.get("why", "").strip() or wrong.get("prompt", "").strip()
        prompt = wrong.get("prompt", "").strip()
    else:
        course_id = next(
            (
                course_id
                for course_id, topic in state["topics"].items()
                if topic.get("misconceptions")
            ),
            None,
        )
        course = COURSES.get(course_id)
        weak = misconceptions[-1]
        prompt = course["transfer"] if course else "請用自己的話解釋這個概念。"

    if not course:
        course = next(iter(COURSES.values()))
    next_review = (datetime.now().date() + timedelta(days=3)).isoformat()
    output = {
        "weakConcept": weak[:160],
        "reviewGoal": "能在未看解答的情況下正確區分概念並說明原因。",
        "prompt": prompt[:500] or course["transfer"],
        "hint": course["hint"][:300],
        "transferScenario": course["transfer"][:500],
        "nextReviewAt": next_review,
        "completionCriteria": "能獨立完成相同概念的新情境，並說明關鍵假設與計算。",
    }

    if model.live():
        schema = {
            "type": "object",
            "properties": {
                key: {"type": "string", "minLength": 1}
                for key in output
            },
            "required": list(output),
            "additionalProperties": False,
        }
        schema["properties"]["nextReviewAt"] = {
            "type": "string",
            "pattern": r"^\d{4}-\d{2}-\d{2}$",
        }
        output = model.generate(
            sid,
            SKILLS["learning-retention-coach"]["instructions"]
            + " 優先複習最近錯題或明確迷思；新情境要改變一個關鍵條件；不得推測能力，不得提供個人投資建議。",
            {"course": course["title"], "goal": course["goal"], "plan": output},
            schema,
        )
    return output, "已依錯題或迷思安排間隔複習"
