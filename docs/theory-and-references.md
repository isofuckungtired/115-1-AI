# 教育理論、資料來源與設計對照

既有文獻核對於 2026-12-09，自我解釋與形成性評量的文獻補核於 2026-12-10。下表說明從研究轉為設計的選擇；系統互動紀錄可供日後評估，目前沒有 FinCoach 自身的學習成效研究。

| 已核對的出版資訊 | 對應本版設計 | 可檢查的行為與適用範圍 |
| --- | --- | --- |
| Wood, D., Bruner, J. S., & Ross, G. (1976). *The role of tutoring in problem solving*. Journal of Child Psychology and Psychiatry, 17(2), 89–100. [DOI](https://doi.org/10.1111/j.1469-7610.1976.tb00381.x) | 困難時提高協助量，能解釋時換一個情境。 | 複利第一次答錯進入方向提示，後續才提高概念與圖像支援。Level 0–5 是本專案的實作選擇。 |
| Mayer, R. E. (2021). *Cognitive Theory of Multimedia Learning*. The Cambridge Handbook of Multimedia Learning, 第三版，57–72。 [Cambridge](https://doi.org/10.1017/9781108894333.008) | 用圖與文字呈現同一計息機制，以互動整合數字、公式與假設。 | 調整年數時數值與曲線共同改變。手機可摺疊輔助區，控制同時顯示的資訊量。 |
| OECD (2024). *PISA 2022 Results (Volume IV): How Financially Smart Are Students?* [OECD](https://doi.org/10.1787/5a849c2a-en) | 用收支、購買力、風險與資訊判讀情境連接概念及決策依據。 | 學員以統一期間、成本、含息口徑比較績效。大學課堂對象與 PISA 評量族群不同。 |
| Bastani et al. (2025). *Generative AI without guardrails can harm learning: Evidence from high school mathematics*. PNAS, 122(26), e2422633122。 [原文](https://doi.org/10.1073/pnas.2422633122) · [更正紀錄](https://pubmed.ncbi.nlm.nih.gov/40833419/) | 在輔助表現之外記錄獨立作答及提示使用，安排新情境檢查。 | 可分別查看提示後作答、遷移題與測驗結果。原研究情境是高中數學。 |
| Lewis et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. Advances in Neural Information Processing Systems 33. [NeurIPS](https://proceedings.neurips.cc/paper/2020/hash/6b493230-Abstract.html) | 在生成前擷取外部資料並保留來源。 | 知識庫上傳後可逐段核對引用。FinCoach 採中文雙字與關鍵字詞頻，檢索實作與原論文的密集向量方法不同。 |
| Ayberkin, D., & Yirik, E. (2026). *A pilot pre–post study of a scaffolded AI chatbot for financial literacy education among university students*. Discover Education, 5, 1068. [Springer](https://doi.org/10.1007/s44217-026-02226-x) | 採用有教學鷹架的金融對話，留下後續評估所需的任務與回饋紀錄。 | 原研究為單組前後測先導研究。若小組要評估長期保留，可另訂前測、延宕後測與比較條件。 |
| Chi, M. T. H., de Leeuw, N., Chiu, M.-H., & LaVancher, C. (1994). *Eliciting Self-Explanations Improves Understanding*. Cognitive Science, 18(3), 439–477. [期刊](https://doi.org/10.1207/s15516709cog1803_3) · [大學典藏](https://education.asu.edu/lcl/publications/chi-m-t-h-de-leeuw-n-chiu-m-h-lavancher-c-1994-eliciting-self-explanations) | 學員用自己的話連結案例資料、限制與選項。 | 在看到回饋前先寫理由，第二輪再說明新條件如何影響選擇。 |
| Black, P., & Wiliam, D. (1998). *Assessment and Classroom Learning*. Assessment in Education: Principles, Policy & Practice, 5(1), 7–74. [期刊](https://doi.org/10.1080/0969595980050102) · [大學典藏](https://www.gla.ac.uk/t4/learningandteaching/files/PGCTHE/BlackandWiliam1998.pdf) | 將作答證據轉成可用於下一步的回饋。 | 以原句與規準指出已呈現的證據與可補充處，讓學員在第二輪重新作答。 |

## 個人 Skills 與教學設計

| Skill | 對應設計 |
| --- | --- |
| `financial-scenario`、`budget-cash-flow-coach` | 以修繕預算、淡季現金流等案例練習金融素養。案例與決策表現對照 OECD 的金融素養情境。 |
| `financial-decision-review` | 用自我解釋收集理由，再以形成性回饋指出四面向證據。第二輪可保持原決策並以新條件重新說明。 |
| `finance-hallucination-check` | 將缺少來源、口徑與日期的說法轉成查證問題，練習辨識金融資訊。 |
| `advice-guardrail` | 將個人化買賣、保證獲利或即時報價要求轉向成本、風險及來源，維持學員自行判斷的空間。Bastani 等人提供保留學習引導的設計參照，其研究場域為高中數學。 |

蘇格拉底式提問與情境學習是本專案採用的教學設計。兩者的專項文獻待補，相關案例與鷹架目前以上表已核對的文獻說明。

## 金融教材與來源界線

六門課的文字、數值案例、答案鍵與簡化假設存於 content/courses.json。圖表由 public/finance.mjs 計算。複利可用固定年利率、每年計息及零追加投入的條件交叉核對。[Investor.gov 複利計算器](https://www.investor.gov/financial-tools-calculators/calculators/compound-interest-calculator)

課程中的報酬率、價格與股利均為教學假設。學員上傳的教材各自保有文件名稱、頁碼或段落、片段識別碼；來源命中僅代表能定位原文，仍須檢查原文的日期、計算口徑與可信度。
