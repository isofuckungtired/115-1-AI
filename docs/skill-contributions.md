# Skill 開發與組員貢獻

FinCoach AI V1.0 第一版基礎系統由李科翰建構。下表記錄已確認的個人 Skills 與共用教學 Skills。[PR #1](https://github.com/isofuckungtired/115-1-AI/pull/1)

| Skill | 功能與開發內容 | 實作與驗收 | 已確認組員 |
| --- | --- | --- | --- |
| socratic-tutoring | 改進單一問題、提示衰退與完整解釋 | teaching.py；複利作答、完整解說及 Live 輸出測試 | 共用 |
| learner-diagnosis | 新增同義詞、矛盾與否定語句標註 | courses.json、diagnose/adapt；比較首次錯誤與遷移證據 | 共用 |
| knowledge-grounding | 評估查詢詞、結果相關度及引用 | materials.py；測 TXT/CSV/PDF、外部來源 ID 被拒 | 共用 |
| financial-visualization | 校對公式、圖例、單位、鍵盤操作 | finance.mjs、widgets.mjs；Node 公式與瀏覽器測試 | 共用 |
| adaptive-assessment | 校訂誘答項、分數與回饋 | assessment.py；六門課組卷、重送防護及成績重載 | 共用 |
| financial-scenario | 交付新手理財案例、提問引導、遷移題與個別化回饋素材 | `content/financial-scenario-materials.json`、`coach/teaching.py`、`coach/assessment.py`；驗證情境接入與錯題回饋 | 郭雅芳 |
| finance-hallucination-check | 檢查理財敘述高風險承諾、誇大報酬與查核清單 | `coach/hallucination.py`、`/api/hallucination-check`、`output.schema.json` 驗證、互動實驗室介面與單元測試通過 | 許安杰（已完成） |
| budget-cash-flow-coach | 引導辨別收入、支出、結餘與預算優先順序 | budget 課程、teaching.py；測試提示內容與角色執行紀錄 | 郭雅芳 |
| advice-guardrail | 護欄規則、轉向回覆與前端提示卡 | `coach/guardrail.py`、`coach/teaching.py`、`public/views.mjs`；攔截、放行、執行紀錄與提示卡測試 | 莊維仁 |
| financial-decision-review | 兩輪決策理由、四項推理面向、原句引用、反思問題與條件改變前後的理由比較 | `coach/decision_review.py`、`/api/scenario/answer`、學習歷程與 `tests/test_decision_review.py`；[PR #6](https://github.com/isofuckungtired/115-1-AI/pull/6) | 李科翰 |

## 修改一個 Skill

1. 在功能分支選取 skills/ 下對應目錄。修改 SKILL.md 的名稱、說明、啟用條件、輸入輸出、限制與範例。新技能應在 coach/registry.py 註冊角色，並加入 output.schema.json。
2. 調整對應角色的伺服器處理與啟用條件。純規則 Skills 的行為由程式與教材共同定義，僅改說明文件不會改變公式或診斷。Live 教師與回饋指令會載入經核對的 Skill 文字。
3. 在 tests/test_classroom.py 增加正例、不該啟用的情境及無效輸出。圖表改動也跑 tests/finance.test.mjs。測試需確認 skillId、agentId、狀態與結果摘要。
4. 重啟後在「系統介紹 → Skills Center」核對用途與流程，再到教室觸發對應操作，回到執行紀錄核對實際結果。
