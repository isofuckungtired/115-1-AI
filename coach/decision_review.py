"""Evidence-based feedback for the two existing scenario rounds."""

import json
import re
import unicodedata

from . import model
from .common import ROOT, Problem, now
from .registry import SKILLS

SKILL = "financial-decision-review"
DIRECTORY = ROOT / "skills" / SKILL
PROFILES = json.loads((DIRECTORY / "references/demo-evidence.json").read_text("utf8"))
RUBRIC = (DIRECTORY / "references/reasoning-rubric.md").read_text("utf8")
LABELS = {
    "data": "資料使用",
    "risk": "風險辨識",
    "limits": "目標與限制",
    "tradeoff": "決策合理性",
}
PROMPTS = {
    "data": "哪兩項案例資料支持你的判斷，兩者有什麼關係？",
    "risk": "若這個假設不成立，你預期會出現什麼後果？",
    "limits": "哪一項金額、期限或比較條件最限制你的選擇？",
    "tradeoff": "選擇這個做法時，你放棄了哪個替代方案，原因是什麼？",
}
GAPS = {
    "data": "補上本輪數字或來源與比較過程。",
    "risk": "連結一個具體風險和後果。",
    "limits": "說明一項條件對可行性的影響。",
    "tradeoff": "連結所選做法與它的取捨。",
}
BASIS = {
    "data": "原文連結了本輪案例資料與判斷。",
    "risk": "原文指出風險來源及可能後果。",
    "limits": "原文解釋一項會影響決策的條件。",
    "tradeoff": "原文的取捨與所選方案一致。",
}
CUES = {
    "data": r"\d|資料|數字|日期|計算|本金",
    "risk": r"風險|安全|煞車|還款|影響|可能|估|虧|缺口|忽略|損失",
    "limits": r"限制|需求|期限|資金|預算|必須|急|目標|本金|條件|修繕|報價|生活費|挪出|通勤|延後|薪水|只能付",
    "tradeoff": r"選|取捨|先|願意|考慮|所以|因為|決定|維持|改變",
}
MARKS = {
    "0": "未呈現",
    "1": "部分呈現",
    "2": "明確呈現",
    "pending": "尚待確認",
    "na": "不適用",
}


def inputs(body):
    reason = body.get("reason")
    if not isinstance(reason, str) or not reason.strip() or len(reason) > 1200:
        raise Problem("請寫下決策理由，最多 1,200 字。")
    confidence = body.get("confidence")
    if confidence is not None and (
        type(confidence) is not int or not 1 <= confidence <= 5
    ):
        raise Problem("信心程度請留白或選 1 到 5。")
    return reason.strip(), confidence


def normalized(text):
    value = unicodedata.normalize("NFKC", text)
    value = re.sub(r"[\s,，、。！!？?；;：:]", "", value)
    value = re.sub(r"^(?:我認為|我覺得|因為|這次|本輪)", "", value)
    return value.replace("塊錢", "元").replace("塊", "元").replace("因此", "所以")


# Entire numerical claims must match, including the direction, units and result.
# Alternatives are limited to equivalent wordings of the same reviewed relation.
DATA_FORMS = {
    (
        "emergency-budget",
        "decision",
    ): (
        r"(?:(?:我|我們)?(?:這個月|本月)?(?:能挪出|能動用|可用|只剩)5000元?(?:跟|和|比)?(?:車行的)?(?:修車費|報價)(?:比)?(?:還少|還差|不足)1000元?)|"
        r"(?:本月|每月)?(?:結餘|剩餘|剩下)(?:只有|為|是)?5000元?(?:但|而)?(?:機車)?(?:修車|修繕)(?:費|費用)?(?:需要|要|是|為)6000元?(?:所以|因此)?(?:還差|缺口為|缺口是|不夠)1000元?"
    ),
    (
        "emergency-budget",
        "retry",
    ): (
        r"(?:(?:薪水|收入)扣掉(?:生活費|支出)(?:剩|剩下)1000元?(?:連同|加上)(?:手邊的|預備金)?3000元?(?:只能付|合計|只能支付)4000元?(?:離|距離)(?:報價|修繕費)(?:還差|還缺)5000元?)|"
        r"(?:結餘|剩餘)1000元?(?:加上|加)預備金3000元?(?:仍|還)?(?:不足以支付|不夠付)9000元?(?:修車|修繕)(?:費|費用)?"
    ),
    (
        "changing-interest",
        "decision",
    ): r"(?:第二年)?(?:用|以)?(?:新本金|本金|餘額)?10500元?(?:乘以|乘上|乘|[×*])(?:第二年(?:的)?)?2%(?:所以|得到|等於|=|是)(?:利息)?210元?",
    (
        "changing-interest",
        "retry",
    ): r"(?:第二年)?(?:用|以)?(?:新本金|本金|餘額)?10500元?(?:乘以|乘上|乘|[×*])(?:第二年(?:的)?)?4%(?:所以|得到|等於|=|是)(?:利息)?420元?",
}


def finding(mark, quote, basis, gap):
    return {"mark": mark, "quote": quote, "basis": basis, "gap": gap}


def demo(scenario, stage, choice, reason):
    profile = PROFILES.get(scenario["id"], {})
    clauses = [s.strip() for s in re.split(r"[。；;！!\n]", reason) if s.strip()]
    stage_rule = profile.get(stage, {})
    canonical = {
        "data": stage_rule.get("data"),
        **{k: profile.get(k) for k in ("risk", "limits", "tradeoff")},
    }
    facts = scenario["facts"] if stage == "decision" else []
    partials = {
        "data": [f["label"] + f["value"] for f in facts],
        "risk": ["可能有風險", "有虧損風險", "有集中風險"],
        "limits": ["需要考慮預算", "有時間限制", "資金有限"],
        "tradeoff": [choice["label"]],
    }
    matches: dict[str, dict[str, str]] = {key: {} for key in LABELS}
    unresolved = []
    for clause in clauses:
        value = normalized(clause)
        if "?" in clause or "？" in clause or len(clause) > 300:
            unresolved.append(clause)
            continue
        recognized = False
        for key in LABELS:
            data_pattern = DATA_FORMS.get((scenario["id"], stage))
            numeric_claim = (
                key == "data" and data_pattern and re.fullmatch(data_pattern, value)
            )
            if numeric_claim or (
                canonical[key] and value == normalized(canonical[key])
            ):
                matches[key]["full"] = clause
                recognized = True
            elif any(value == normalized(part) for part in partials[key]):
                matches[key]["partial"] = clause
                recognized = True
        if not recognized:
            unresolved.append(clause)

    if scenario["id"] == "emergency-budget" and "full" in matches["data"]:
        matches["limits"].setdefault("partial", matches["data"]["full"])

    rows = {}
    for key in LABELS:
        matched = matches[key]
        if key == "risk" and profile and profile["risk"] is None:
            rows[key] = finding(
                "na", "", "本題只比較已知費率下的淨損益。", "此題無須另設市場波動情境。"
            )
        elif "full" in matched:
            # A verified calculation remains evidence alongside unrelated planning details.
            # Another figure or a retraction makes the numerical claim ambiguous.
            uncertain = (
                unresolved
                if key != "data"
                else [
                    s
                    for s in unresolved
                    if re.search(
                        r"\d|數字|計算|算錯|不對|錯誤|不成立|說錯|其實|相反|錯了|才對",
                        s,
                    )
                ]
            )
            if uncertain or (
                key == "tradeoff" and choice["id"] != stage_rule.get("choice")
            ):
                rows[key] = finding(
                    "pending",
                    matched["full"],
                    "部分語句可核對，但完整理由或選項與原文的關係仍待確認。",
                    GAPS[key],
                )
            else:
                rows[key] = finding(
                    "2",
                    matched["full"],
                    BASIS[key],
                    "可再說明此判斷在哪些條件下會改變。",
                )
        elif "partial" in matched and not unresolved:
            rows[key] = finding(
                "1",
                matched["partial"],
                "提到相關資訊或做法，尚未解釋完整關係。",
                GAPS[key],
            )
        else:
            cue = next(
                (s for s in unresolved if re.search(CUES[key], s)),
                matched.get("partial"),
            )
            if (
                not cue
                and unresolved
                and not any(
                    re.search(pattern, s)
                    for s in unresolved
                    for pattern in CUES.values()
                )
            ):
                cue = unresolved[0]
            if cue:
                rows[key] = finding(
                    "pending",
                    cue[:300],
                    "規則無法確認這段話在本情境是否成立。",
                    GAPS[key],
                )
            else:
                rows[key] = finding(
                    "0", "", "理由中未找到可辨認的此面向證據。", GAPS[key]
                )
    focus = next((k for k in LABELS if rows[k]["mark"] in ("0", "1", "pending")), None)
    prompts = (
        PROMPTS
        if stage == "decision"
        else {
            "data": "條件改變後，哪個數字或來源需要重新核對？",
            "risk": "這次的條件改變後，你最想先確認哪一個可能的後果？",
            "limits": "新的限制對你原先能採取的做法有什麼影響？",
            "tradeoff": "在新的條件下，哪一項取捨支持你這次的選擇？",
        }
    )
    return {
        "dimensions": rows,
        "question": prompts[focus]
        if focus
        else "如果只能改變一個條件，哪項改變會讓你重新考慮這個選擇？",
    }


def compare(previous, current):
    if previous is None:
        return "第一輪沒有可比較的理由紀錄，這次只呈現第二輪證據。"
    before = previous["review"]["dimensions"]
    changes = [
        f"{label}由「{MARKS[before[k]['mark']]}」轉為「{MARKS[current[k]['mark']]}」"
        for k, label in LABELS.items()
        if before[k]["mark"] != current[k]["mark"]
    ]
    changed_quotes = [
        label
        for k, label in LABELS.items()
        if before[k]["quote"] != current[k]["quote"]
    ]
    if changed_quotes:
        changes.append("引文不同的面向為" + "、".join(changed_quotes))
        for key, label in LABELS.items():
            old, new = before[key]["quote"], current[key]["quote"]
            if old and new and old != new:
                changes.append(
                    f"{label}第一輪引用「{old[:90]}」，第二輪引用「{new[:90]}」"
                )
                break
    return (
        "。".join(changes) + "。"
        if changes
        else "兩輪各面向的標記與引文相同；可對照原文檢查新條件是否已納入。"
    )


def review(sid, scenario, stage, choice, reason, previous):
    if model.live():
        schema = SKILLS[SKILL]["outputSchema"]
        # Comparison is assembled from the validated assessments, never inferred from choice IDs.
        contract = {
            **schema,
            "properties": {
                k: v for k, v in schema["properties"].items() if k != "comparison"
            },
            "required": ["dimensions", "question"],
        }
        prior = (
            None
            if previous is None
            else {k: previous[k] for k in ("choice", "reason", "review")}
        )
        practice = scenario["practice"]
        context = {
            "case": scenario["scenario"],
            "facts": scenario["facts"],
            "stage": stage,
            "condition": practice["retryScenario"]
            if stage == "retry"
            else scenario["scenario"],
            "task": practice["retryQuestion" if stage == "retry" else "question"],
            "choice": choice["label"],
            "choiceOutcome": choice["outcome"],
            "reason": reason,
            "prior": prior,
        }
        result = model.generate(
            sid, SKILLS[SKILL]["instructions"] + "\n" + RUBRIC, context, contract
        )
        for row in result["dimensions"].values():
            quote = row["quote"]
            if (
                (quote and (not quote.strip() or quote not in reason))
                or (row["mark"] in {"1", "2"} and not quote)
                or (row["mark"] in {"0", "na"} and quote)
            ):
                raise Problem("推理回饋的引文無法核對，請重新提交。", 502)
        if not re.fullmatch(r"[^?？]+[?？]", result["question"].strip()):
            raise Problem("反思問題格式無法驗證，請重新提交。", 502)
    else:
        result = demo(scenario, stage, choice, reason)
    result["comparison"] = (
        compare(previous, result["dimensions"]) if stage == "retry" else None
    )
    return result, (
        "第一輪" if stage == "decision" else "第二輪"
    ) + "四面向推理證據已檢視"


def record_round(state, registry, scenario, stage, choice, body, challenge):
    reason, confidence = inputs(body)
    history = state.setdefault("decisionReviews", [])
    attempt = next(
        (a for a in reversed(history) if a["id"] == challenge.get("reviewId")), None
    )
    previous = attempt["decision"] if attempt else None
    result = registry.run(
        "assessment",
        SKILL,
        "金融決策推理與反思",
        lambda: review(registry.sid, scenario, stage, choice, reason, previous),
    )
    if attempt is None:
        attempt = {
            "id": len(history) + 1,
            "scenarioId": scenario["id"],
            "title": scenario["title"],
            "decision": None,
            "retry": None,
        }
        history.append(attempt)
        challenge["reviewId"] = attempt["id"]
    attempt[stage] = {
        "at": now(),
        "choice": choice["label"],
        "reason": reason,
        "confidence": confidence,
        "mode": "Live AI" if model.live() else "Demo",
        "review": result,
    }
