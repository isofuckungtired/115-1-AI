# V1 專案設計與交付結構

```text
115-1-AI/
├── README.md、AGENTS.md、.env.example、.gitignore、.vercelignore、.python-version
├── app.py                         Flask 同源入口、匿名 Cookie、API 與交易協調
├── coach/
│   ├── __init__.py、common.py      教案載入、狀態、輸入檢查
│   ├── teaching.py、registry.py   鷹架、角色路由、受信任 Skill 與可觀察紀錄
│   ├── assessment.py、model.py    組卷評分、回饋、Gemini Adapter
│   ├── scenarios.py、decision_review.py  案例索引、兩輪理由評閱與比較
│   ├── guardrail.py、hallucination.py     教室護欄及實驗室敘述查核
│   └── materials.py、store.py     解析、索引、檢索、持久化與額度
├── content/
│   ├── courses.json               課程、題庫、診斷及遷移資料
│   ├── financial-scenario-materials.json  情境案例、選項及回合條件
│   ├── library-materials.json     中英詞彙、公式範例與教材活動
│   └── dev-skills.json           三個開發輔助 Skills 的展示資料
├── public/
│   ├── index.html、style.css      網站外殼、響應式版型
│   ├── app.mjs、views.mjs         導覽、事件、七頁與互動操作
│   └── finance.mjs、widgets.mjs   六項金融模擬、圖表與輸入驗證
├── skills/
│   ├── socratic-tutoring/         每個目錄含 SKILL.md 與 output.schema.json
│   ├── learner-diagnosis/
│   ├── knowledge-grounding/
│   ├── financial-visualization/
│   ├── adaptive-assessment/
│   ├── financial-scenario/
│   ├── finance-hallucination-check/
│   ├── budget-cash-flow-coach/
│   ├── financial-decision-review/
│   └── advice-guardrail/
├── .claude/skills/                Frontend UI Engineering、Accessibility Engineering、unslop
├── .github/workflows/a11y.yml     無障礙稽核
├── scripts/                      build.mjs、check-js.mjs、a11y-audit.mjs
├── tests/                        公式、教室、決策評閱、瀏覽器及 PostgreSQL 測試
├── docs/                         動機、設計、架構、文獻、分工、無障礙及驗收
└── package.json、requirements.txt、requirements-dev.txt、vercel.json
```

instance/ 是執行時的 SQLite 資料，dist/ 是產生的靜態檔。兩者均排除於 Git。

## 頁面與評量約定

首頁提供入口與原理圖。學習中心可閱讀單元、完成兩輪理由評閱與測驗。教室可選模式、示意圖、教材與協助量，文字提問會經理財建議護欄判斷。知識庫的自建主題採「原文查證」練習模板。實驗室即時依輸入重算，也提供金融敘述查核。歷程只顯示該階段實際事件，系統介紹可供老師查看角色分工、文獻與每次 Skill 執行。

單元測驗全對計為完成；同一課程可重做。教室診斷、遷移驗證、單元成績及兩輪決策反思各自保存。「獨立作答」統計提示或講解介入前的可判讀作答；規則命中僅是證據線索。時間依前景學習頁面心跳計算，離開、長時間閒置或關閉分頁之間的空檔會略過。

## 已知限制與下一代

- 詞彙式檢索與規則診斷可能漏掉同義詞或誤解否定句。可先建立有人工標註的查詢與作答集，再比較改良方法。
- 第一代組卷使用教師題庫與選項洗牌。後續可加入審核過的新案例、延宕再測及難度校準。
- 掃描 PDF 需先 OCR，圖片辨識需 Live 並由學員核對。尚無即時行情。
- 匿名 Cookie 缺少跨裝置復原。Session 是小型課堂資料聚合，資料量成長時應拆成分表、分頁記錄與物件儲存。
- 實體裝置語音、外部模型與雲端部署需在小組環境複驗。下一版可加入登入、教材保留期限設定與可攜學習紀錄。
