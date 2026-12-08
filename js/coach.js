let coachCases = [];
let currentCaseIndex = 0;
let habitScore = 0;
const reviewedCases = new Set();

function updateHud() {
  const countEl = document.getElementById("completedCount");
  const scoreEl = document.getElementById("checkHabitScore");
  if (countEl) countEl.textContent = `${reviewedCases.size} / ${coachCases.length || 3}`;
  if (scoreEl) scoreEl.textContent = String(habitScore);
}

function renderTabs() {
  const tabsEl = document.getElementById("caseTabs");
  if (!tabsEl) return;
  tabsEl.innerHTML = "";
  coachCases.forEach((item, idx) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "case-tab" + (idx === currentCaseIndex ? " active" : "");
    btn.textContent = `案例 ${idx + 1}：${item.topic}`;
    btn.onclick = () => selectCase(idx);
    tabsEl.appendChild(btn);
  });
}

function renderOutput(concept, flags, sources) {
  const conceptEl = document.getElementById("outConcept");
  const flagsEl = document.getElementById("outFlags");
  const sourcesEl = document.getElementById("outSources");

  if (conceptEl) conceptEl.textContent = concept;
  if (flagsEl) {
    flagsEl.innerHTML = flags.map((f) => `<li>${escapeHtml(f)}</li>`).join("");
  }
  if (sourcesEl) {
    sourcesEl.innerHTML = sources.map((s) => `<li>${escapeHtml(s)}</li>`).join("");
  }
}

function selectCase(idx) {
  if (!coachCases[idx]) return;
  currentCaseIndex = idx;
  const item = coachCases[idx];
  const inputEl = document.getElementById("coachInput");
  if (inputEl) inputEl.value = item.prompt;
  renderTabs();
  renderOutput(item.conceptGuide, item.hallucinationFlags, item.checkSources);
}

function runCoachAnalysis() {
  const inputEl = document.getElementById("coachInput");
  const text = inputEl ? inputEl.value.trim() : "";
  if (!text) return;

  const matchedIndex = coachCases.findIndex((c) => text === c.prompt);
  if (matchedIndex !== -1) {
    currentCaseIndex = matchedIndex;
    const item = coachCases[matchedIndex];
    renderTabs();
    renderOutput(item.conceptGuide, item.hallucinationFlags, item.checkSources);
    if (!reviewedCases.has(matchedIndex)) {
      reviewedCases.add(matchedIndex);
      habitScore += 20;
      updateHud();
    }
    return;
  }

  const flags = [];
  if (/穩賺|保證|一定|絕對|免稅|不會虧|必漲/.test(text)) {
    flags.push("偵測到「穩賺／保證／一定／免稅／不會虧」等絕對化或過度承諾字眼，投資商品與稅制條件需核對實際規範。");
  }
  if (/\d+\s*%|元|倍|年化/.test(text)) {
    flags.push("偵測到具體數字或報酬／金額敘述，若缺少來源與時間區間，需留意數據幻覺或片面擷取。");
  }
  if (/法條|規定|公告|金管會|財政部|稅/.test(text)) {
    flags.push("涉及法規、稅制或主管機關規定，建議回查最新官方公告，避免使用舊規則或 AI 推測條文。");
  }
  if (flags.length === 0) {
    flags.push("即使敘述語氣流暢，仍需確認是否包含明確來源、適用條件與最新時效，避免單憑 AI 回答直接做財務決策。");
  }

  const concept =
    "理財新手在評估任何投資工具或建議時，應先釐清資金用途、風險承受度與商品特性，並保留足夠的緊急預備金。";
  const sources = [
    "投信官網公開說明書與產品資訊",
    "公開資訊觀測站（MOPS）或主管機關（金管會、財政部）官方網站"
  ];

  renderOutput(concept, flags, sources);
  habitScore += 10;
  updateHud();
}

function resetCoach() {
  if (coachCases.length > 0) {
    selectCase(0);
  }
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

async function initCoach() {
  try {
    const res = await fetch("data/cases.json");
    if (res.ok) {
      coachCases = await res.json();
    }
  } catch (_) {}

  if (!Array.isArray(coachCases) || coachCases.length === 0) {
    coachCases = [
      {
        topic: "ETF 與配息風險",
        prompt: "AI 跟我說買高股息 ETF 每年穩賺 12% 配息，而且配息完全免稅、本金絕對不會虧損，我把所有存款拿去歐印好嗎？",
        conceptGuide: "高股息 ETF 是一籃子配息較高的股票組合，配息與淨值皆隨市場波動，需搭配資產配置與緊急預備金。",
        hallucinationFlags: [
          "「每年穩賺 12% 配息」：配息率會隨成分股獲利與市場環境浮動。",
          "「配息完全免稅」：國內股利課稅與二代健保補充保費需依最新法規核對。"
        ],
        checkSources: ["投信官網公開說明書", "財政部稅務入口網"]
      }
    ];
  }

  renderTabs();
  selectCase(0);
  updateHud();
}

initCoach();
