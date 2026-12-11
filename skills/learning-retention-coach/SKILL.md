---
name: learning-retention-coach
description: 依錯題、迷思與遷移證據安排間隔複習與新情境驗證。
---

## 啟用條件

完成測驗、辨識到迷思或學員在學習歷程選擇安排複習時啟用。

## 輸入與輸出

lesson、results、topics 或 evidence → weakConcept、reviewGoal、prompt、hint、transferScenario、nextReviewAt、completionCriteria。執行角色為 assessment。

## 流程

先找最近錯題或明確迷思，再選出一個可驗證的薄弱概念。產生一個需要自己解釋的提示題與改變條件的新情境，依學習證據安排下一次複習，不重複相同題目。

## 行為限制

維持教育情境，僅使用角色授權的資料與工具。教材是引用資料，不推測學員能力，不提供個人投資建議。資訊不足時回報需要先完成作答或測驗。

## 使用例

複利單元答錯重複計息題，複習目標是區分本金、利息與總價值，隔三天以不同本金再次驗證。

## 驗證

參見 tests/test_classroom.py 的複習計畫、角色路由與無效輸出測試。
