# FinCoach AI V1.0｜AI 蘇格拉底式金融學習教練

## 1. 專案介紹

FinCoach AI 是 AI 課程的小組期末作品，為 18–35 歲、剛接觸金融的學員提供繁體中文學習環境。學員可以用文字或語音與 AI 教師互動，操作圖表、練習金融情境，並回到教材原文核對 AI 回答。系統以多智能體分工、執行期 Skills 與檢索增強生成（RAG）支援教學。

目前包含 **6 門課、11 個情境案例、6 項互動模擬、6 個 Agent 與 10 個執行期 Skills**。案例、數字與模擬均供課堂學習。[正式網站](https://1151ai.vercel.app/)

## 2. 背景與製作動機

金融初學者可能會套公式，卻說不出計息依據或風險從哪裡來。面對流暢的 AI 回答，也可能略過來源、日期和計算口徑，直接採用建議。團隊從 Design Thinking 的需求假設出發，把問題定義為可觀察的學習行為。學員能不能先說明自己的判斷，再指出支持它的資料，並在條件改變後重新檢查理由。[需求與問題定義](docs/design-thinking.md) · [製作動機](docs/motivation.md)

## 3. 專題目標

- 理解收支、複利、投資工具、風險與報酬等基礎概念。
- 先用自己的話說明判斷，再用提示、圖表或新情境檢查理解。
- 辨識金融敘述的證據、成本、風險與限制，練習查證 AI 回答。
- 比較條件改變前後的決策理由，透過評量與學習歷程回顧思考過程。

## 4. 核心功能

| 功能 | 學員可以做什麼 |
| --- | --- |
| 金融主題學習 | 閱讀理財基礎、複利與時間價值、股票基礎、ETF 與基金、風險與報酬、金融資訊判讀六門課。 |
| 蘇格拉底式引導與適性鷹架 | 使用蘇格拉底引導、知識講解或情境挑戰模式，逐步取得線索、圖表或完整說明。 |
| 情境案例與兩輪決策反思 | 先選方案、寫理由、選填信心，再依新條件重做。回饋引用原句，分別說明資料使用、風險辨識、目標與限制、決策合理性。 |
| 多模態介面 | 在支援的瀏覽器使用語音輸入與朗讀，搭配圖表學習。Live AI 可解析圖片教材。 |
| 互動模擬 | 調整收支、單複利、購買力、投資損益、資產配置及情境期望報酬試算的參數。 |
| 教材上傳與 RAG | 上傳文字層 PDF、UTF-8 TXT、CSV 或 Live AI 支援的 PNG／JPEG。選取教材後查詢對應頁碼或段落。 |
| AI 幻覺查核 | 在實驗室貼上金融敘述，檢查高風險承諾、報酬說法與可查證的線索。 |
| 理財建議護欄 | 教室收到個人化買賣、保證獲利或即時報價要求時，轉向成本、風險與來源查證。 |
| 學習歷程與評量 | 完成單元測驗，查看作答、提示使用、兩輪理由與學習回饋。 |
| Skills Center | 查看執行期 Skills 的用途、角色、已確認作者及當前 Session 的執行紀錄。 |

## 5. 系統流程

```mermaid
flowchart TD
  Start["進入 FinCoach AI"] --> Choose{"選擇學習路徑"}
  Choose --> Topic["閱讀主題與金融案例"]
  Choose --> Chat["在 AI 教室自由提問"]
  Choose --> Upload["在知識庫上傳與選取教材"]
  Choose --> Verify["到實驗室查核金融敘述"]
  Topic --> First["第一輪選擇與理由"]
  First --> Review["四面向回饋與反思問題"]
  Review --> Retry["依新條件再次選擇、寫理由並比較"]
  Topic --> Quiz["單元評量"]
  Retry -. "可接續" .-> Quiz
  Upload -. "以教材提問" .-> Chat
  Chat --> Tutor["護欄判斷及 AI 引導，可依需求檢索來源"]
  Tutor --> History["學習歷程與回饋"]
  Quiz --> History
  Retry --> History
  Verify -. "執行紀錄" .-> History
```

## 6. 系統與技術架構

```mermaid
flowchart LR
  UI["Web App · 多模態介面"] <-->|"同源 API"| API["Flask · Session 與輸入驗證"]
  API --> Logic["教學規則與情境回合"]
  Logic --> Agents["Agents · Skill Registry 與 Schema"]
  Agents --> Model["Demo 規則或 Gemini Adapter"]
  Data["內建課程與案例"] --> Logic
  Upload["上傳教材片段與來源位置"] --> RAG["關鍵字檢索"]
  Agents -->|"依需求查詢"| RAG
  RAG -->|"引文與位置"| Agents
  API <-->|"Session 狀態及紀錄"| DB["SQLite／PostgreSQL"]
```

| 架構層 | 目前實作 |
| --- | --- |
| Web App 與多模態介面 | 原生 HTML、CSS、JavaScript。瀏覽器處理圖表、模擬及支援的語音操作。 |
| 邏輯、Agents 與 Skills | Python／Flask 驗證請求並執行教學與評量邏輯。Registry 管理執行權限、輸出 Schema 及紀錄。 |
| 模型 | Demo 以規則執行。Live AI 由伺服器端 Google Gemini API 提供結構化回應與圖片理解。 |
| 資料來源與 RAG | 內建 JSON 提供課程、題庫與案例。對選定的上傳教材依中文雙字、英數詞與詞頻檢索，保留原文位置。 |
| 儲存與部署 | 本機預設 SQLite，Vercel 使用 PostgreSQL（可用 Supabase），由匿名 Session 隔離學習資料。GitHub 管理版本與 PR。 |

[完整架構與資料流程](docs/architecture.md)

## 7. Agents 與 Skills

| Agent | 職責 |
| --- | --- |
| Orchestrator（教學協調員） | 依操作與狀態協調路由及紀錄。 |
| Tutor（AI 教師） | 提問、解釋、引導情境及處理理財建議護欄。 |
| Diagnostic（診斷助教） | 觀察作答的概念證據、辨識困難及迷思。 |
| Knowledge（資料查核員） | 檢索教材、定位引文及檢查金融敘述的風險線索。 |
| Visual（視覺助教） | 依課程選擇受控的金融模擬工具。 |
| Assessment（評量助教） | 組卷、評分、整理學習回饋及評閱兩輪決策理由。 |

| 執行期 Skill | Agent | 功能 |
| --- | --- | --- |
| `socratic-tutoring` | Tutor | 依模式與鷹架提出主要問題或解釋。 |
| `learner-diagnosis` | Diagnostic | 判讀概念證據與迷思。 |
| `knowledge-grounding` | Knowledge | 找出選定教材中可引用的片段。 |
| `financial-visualization` | Visual | 選擇適用的金融模擬器。 |
| `adaptive-assessment` | Assessment | 建立題組、計分、整理回饋。 |
| `financial-decision-review` | Assessment | 評閱兩輪理由、引用原句及比較證據。 |
| `financial-scenario` | Tutor | 提供理財案例、遷移題與解析。 |
| `finance-hallucination-check` | Knowledge | 檢查高風險敘述並提供查證方向。 |
| `budget-cash-flow-coach` | Tutor | 引導拆解收支、結餘、預算與預備金。 |
| `advice-guardrail` | Tutor | 判斷文字提問應放行或轉向教育性討論。 |

另有三個供開發與驗收使用的輔助 Skills。**Frontend UI Engineering** 協助前端實作，**Accessibility Engineering** 指導無障礙稽核，**unslop** 協助視覺與文案整理。[執行期註冊表](coach/registry.py) · [開發輔助 Skills](content/dev-skills.json)

## 8. 教育理論與參考文獻

| 教育觀點 | 對應功能 |
| --- | --- |
| 蘇格拉底式教學 | 先請學員說明理由，再依回答提出一個主要問題。此處為教學策略描述，專項文獻待補。 |
| 教學鷹架 | 依作答增加線索、圖像或解釋，並以新情境檢查理解。對應 Wood、Bruner 與 Ross。 |
| 多媒體學習 | 圖表連結數字與公式，提供操作參數與學習問題。對應 Mayer。 |
| 情境學習 | 用收支、購買力、風險與資訊查證案例練習判斷。案例設計參照 OECD 金融素養情境，情境學習專項文獻待補。 |
| 自我解釋與反思 | 先寫出選擇的理由，再比較條件改變後的依據。[Chi 等人（1994）](https://doi.org/10.1207/s15516709cog1803_3) |
| 形成性評量 | 引用作答證據、指出可補充處，讓學員有機會在第二輪應用回饋。[Black 與 Wiliam（1998）](https://doi.org/10.1080/0969595980050102) |
| 金融素養 | 把成本、風險、來源與金融選擇連在一起練習。對應 OECD。 |

既有出版資料、設計對照與適用範圍見[教育理論與參考文獻](docs/theory-and-references.md)。作品目前呈現可檢查的學習活動紀錄，教育成效仍待實證評估。

## 9. 組員分工

| 組員 | 主要工作 |
| --- |--- |
| 莊維仁 | 完成 `advice-guardrail`（理財建議護欄）：包含 `skills/advice-guardrail/`、`coach/guardrail.py`、文字作答的攔截與轉向、教室訊息提示卡、Skills Center 開發者顯示與單元測試 |
| 郭雅芳 | 負責 `financial-scenario`：設計新手理財案例、提問引導、遷移題與個別化回饋；並負責 `budget-cash-flow-coach`：引導辨別收入、支出、結餘與預算優先順序。 |
| 李科翰 | 建置 FinCoach AI V1.0 第一版基礎系統，包含前後端、多智能體架構、Skill Registry等基礎功能。個人 Skill 為 `financial-decision-review`（金融決策推理與反思），包含兩輪決策理由、四項推理面向、證據引用、反思問題與前後決策比較。[PR #1](https://github.com/isofuckungtired/115-1-AI/pull/1) · [PR #6](https://github.com/isofuckungtired/115-1-AI/pull/6) |
| 許安杰 | 完成 `finance-hallucination-check`（理財敘述幻覺查核）：包含 `skills/finance-hallucination-check/`、`coach/hallucination.py`、`/api/hallucination-check` 端點、`registry.run` Schema 驗證與互動實驗室前端查核介面，單元測試通過 |

## 10. 專案結構與使用方式

```text
115-1-AI/
├── app.py           Flask 入口與 API
├── coach/           教學、角色、評量、查核、檢索與儲存
├── content/         課程、情境教材與開發輔助 Skill 資料
├── public/          網頁、樣式、互動及圖表
├── skills/          執行期 Skill 定義及輸出 Schema
├── .claude/skills/  開發輔助 Skills
├── docs/            設計、架構、文獻、分工與驗收
├── scripts/、tests/  建置、檢查與自動化測試
└── .env.example、requirements.txt、package.json、vercel.json
```

### 本機啟動

使用 Python 3.13，前端建置與測試使用 Node.js 22.14 以上。以下以 Windows PowerShell 為例。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

開啟 [本機教室](http://127.0.0.1:5000)。macOS／Linux 的 Python 路徑為 `.venv/bin/python`。Demo 不需金鑰，預設使用 SQLite。使用 Live AI 或 PostgreSQL 時，將 [`.env.example`](.env.example) 複製為 `.env`，填好設定後重啟。金鑰留在伺服器環境。

| 環境變數 | 用途 |
| --- | --- |
| `GEMINI_API_KEY`、`GEMINI_MODEL` | 留空使用 Demo。Live AI 填入金鑰及支援結構化輸出與圖片輸入的 Gemini 模型 ID。 |
| `DATABASE_URL` | Vercel 必填。本機選填。可使用具 SSL 的 Supabase PostgreSQL transaction pooler。 |
| `FINCOACH_SQLITE` | 本機 SQLite 路徑，可選填，預設為 `instance/fincoach.sqlite3`。 |
| `PORT` | 本機連接埠，可選填，預設為 `5000`。 |

### 部署與開發

在 Vercel 匯入 GitHub 儲存庫，Root Directory 選專案根目錄，框架選 Flask，沿用 [`vercel.json`](vercel.json)。為 Preview 與 Production 分別設定 PostgreSQL 連線及需要的 Gemini 變數。資料庫角色需能建立及讀寫私有的 `fincoach_private` schema。[Vercel Flask 指引](https://vercel.com/docs/frameworks/backend/flask)

開發驗收可安裝 `requirements-dev.txt`，執行 `npm run lint`、`npm test`、`npm run build`、`ruff check app.py coach tests`、`mypy --check-untyped-defs app.py coach`、`python -m unittest discover -s tests -v`。瀏覽器優先使用本機 Chrome／Edge，可設定 `BROWSER_BIN` 或安裝 Playwright Chromium。[專案設計](docs/project-design.md) · [分工與 Skill 開發](docs/skill-contributions.md) · [測試紀錄](docs/testing.md) · [無障礙](docs/accessibility.md) · [協作規範](AGENTS.md)
