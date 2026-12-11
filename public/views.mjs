import { chart, widget, esc as e, num } from "./widgets.mjs";
import { simulate, tools } from "./finance.mjs";
export const names = {
  home: "首頁",
  courses: "學習中心",
  room: "AI 互動教室",
  library: "教材知識庫",
  lab: "互動實驗室",
  history: "學習歷程",
  about: "系統介紹",
};
const link = (href, label, primary = false) =>
  `<a class="button ${primary ? "primary" : ""}" href="#${e(href)}">${e(label)}</a>`;
const btn = (key, label, extra = "") =>
  `<button data-act="${key}" ${extra}>${e(label)}</button>`;
const card = (title, body) =>
  `<article class="card"><h3>${e(title)}</h3>${body}</article>`;
const section = (title, html, id = "") =>
  `<section class="section"${id ? ` id="${e(id)}" tabindex="-1"` : ""}><h2>${e(title)}</h2>${html}</section>`;
const options = (items, selected) =>
  items
    .map(
      ([id, name]) =>
        `<option value="${e(id)}" ${id === selected ? "selected" : ""}>${e(name)}</option>`,
    )
    .join("");
const roleCards = (s) =>
  Object.values(s.roles)
    .map(([name, desc]) => card(name, `<p>${e(desc)}</p>`))
    .join("");
const devSkillCards = (s) =>
  (s.devSkills || [])
    .map((sk) =>
      card(
        sk.name,
        `<p>${e(sk.description)}</p><p><span class="tag">開發用 · 不參與教學路由</span></p><small>${e(sk.license)} · 更新 ${e(sk.updated)}</small><p><a href="${e(sk.source)}" target="_blank" rel="noreferrer">SKILL.md 來源</a>${sk.checklist ? ` · <a href="${e(sk.checklist)}" target="_blank" rel="noreferrer">無障礙檢查表</a>` : ""}</p>`,
      ),
    )
    .join("");
function courseCards(s) {
  return s.courses
    .map(
      (c) =>
        `<article class="card course"><h3>${e(c.title)}</h3><p>${e(c.goal)}</p>${link("courses/" + c.id, "閱讀單元 →")}</article>`,
    )
    .join("");
}
function courseDiagram(c) {
  const figure = (title, body, note = "", action) =>
    `<figure class="lesson-visual" data-lesson-diagram="${e(c.id)}"><figcaption>${title}</figcaption>${body}${note ? `<p class="diagram-note">${note}</p>` : ""}${action ? `<div class="diagram-action">${link(action.href, action.label, true)}</div>` : ""}</figure>`;
  const flow = (items, className = "") =>
    `<ol class="diagram-flow ${className}">${items.map((item, index) => `<li><small>${String(index + 1).padStart(2, "0")}</small><strong>${item[0]}</strong><span>${item[1]}</span></li>`).join("")}</ol>`;
  switch (c.id) {
    case "budget":
      return figure(
        "收支安排：先算出當月結餘",
        flow([
          ["月收入", "30,000 元"],
          ["固定支出", "−18,000 元"],
          ["其他支出", "−7,000 元"],
          ["當月結餘", "5,000 元"],
        ]),
        "結餘不是收入；突發支出還要再確認可動用的預備金。",
        { href: "lab/budget", label: "試著調整收入與支出 →" },
      );
    case "compound":
      return figure(
        "單利與複利成長示意",
        chart(simulate("compound", [10000, 5, 10]), ["單利", "複利"]),
        "教學模擬：本金 10,000 元、年利率 5%、每年計息一次；不代表固定或保證報酬。",
        { href: "lab/compound", label: "試著改變利率與年數 →" },
      );
    case "stock":
      return figure(
        "股票總損益：價差加上股利",
        `<div class="stock-equation"><div><small>賣出價 − 買進價</small><strong>47 − 50 = −3 元</strong></div><div><small>每股現金股利</small><strong>+ 2 元</strong></div><div class="equation-total"><small>每股損益</small><strong>−1 元</strong></div></div><p class="equation-final">−1 元 × 100 股 = <strong>虧損 100 元</strong></p>`,
        "教學案例假設沒有交易稅費。",
        { href: "lab/return", label: "試著改變買賣價與股利 →" },
      );
    case "etf":
      return figure(
        "看組合權重，不只數 ETF 檔數",
        `<ul class="overlap-list"><li><div class="overlap-heading"><strong>ETF A</strong><span>組合權重 50%</span></div><div class="overlap-track" aria-hidden="true"><span></span></div><p>持股重疊 60% × 組合權重 50% = 30%</p></li><li><div class="overlap-heading"><strong>ETF B</strong><span>組合權重 50%</span></div><div class="overlap-track" aria-hidden="true"><span></span></div><p>持股重疊 60% × 組合權重 50% = 30%</p></li></ul><p class="equation-final">共同持股曝險：30% + 30% = <strong>60%</strong></p>`,
        "簡化示意：兩檔各占一半，且各自有 60% 持股重疊。",
        { href: "lab/allocation", label: "試著調整組合資產權重 →" },
      );
    case "risk":
      return figure(
        "期望報酬是加權平均，不是保證結果",
        `<div class="risk-start"><small>期初金額</small><strong>10,000 元</strong></div><div class="risk-outcomes"><div><small>50% 情境</small><strong>上漲 20%</strong><span>12,000 元</span></div><div><small>50% 情境</small><strong>下跌 10%</strong><span>9,000 元</span></div></div><p class="equation-final">加權期望金額 = 50% × 12,000 + 50% × 9,000 = <strong>10,500 元（期望報酬 5%）</strong></p>`,
        "單次結果仍可能上漲或下跌；期望值不表示每次都會得到 5%。",
        { href: "lab/risk", label: "試著改變情境機率與報酬 →" },
      );
    case "sources":
      return figure(
        "看到報酬數字，依序查核",
        flow([
          ["來源", "找原始發布者"],
          ["期間", "確認起訖日期"],
          ["口徑", "是否含息與費用"],
          ["資料", "查看原始數據"],
          ["重算", "檢查能否驗證"],
        ], "source-flow"),
        "重要條件缺漏時，先保留判斷，不把聲稱當成已驗證結果。",
        { href: "lab/check", label: "試著查核一則金融資訊 →" },
      );
    default:
      return "";
  }
}
export function home(s) {
  const heroChart = chart(
    simulate("compound", [10000, 5, 20]),
    ["單利", "複利"],
    true,
  );
  return `<section class="hero"><div><p class="eyebrow">先判斷，再查證</p><h1>金融學習教室</h1><p>從一個問題開始，練習用自己的話解釋金融概念。與 AI 教師對話，用圖表檢查想法，再到新情境試一次。</p><div class="row">${link("courses", "開始學習 →", true)}${link("room/" + s.current, "繼續學習")}</div></div><figure><figcaption>同樣的一萬元，二十年後差多少？</figcaption>${heroChart}<figcaption>模擬 · 年利率 5%，每年計息一次</figcaption></figure></section>${section("學習主題", '<div class="grid">' + courseCards(s) + "</div>")}${section("為什麼設計這間教室", "<p>直接讀答案容易略過判斷依據。教室會留下每次作答、提示與教材來源，讓你回頭看自己如何形成判斷。</p>")}${section("協作教學團隊", '<div class="grid">' + roleCards(s) + "</div>")}`;
}
export function courses(s, c, id) {
  if (!id)
    return (
      '<h1>學習中心</h1><p>選一個想理解的主題，從情境與診斷問題開始。</p><div class="grid">' +
      courseCards(s) +
      "</div>"
    );
  const quiz = s.quizzes[c.id],
    result = s.results.filter((x) => x.course === c.id).at(-1),
    t = s.topics[c.id] || {};
  const nextCourse = s.courses[s.courses.findIndex((item) => item.id === c.id) + 1],
    nextStep =
      result && !quiz
        ? result.score < result.total
          ? section(
              "建議下一步",
              `<div class="learning-next-step"><p>有題目還需要複習。先查看已展開的錯題，再重新作答確認觀念。</p><div class="row">${btn("scrollTo", "前往複習錯題 ↓", 'data-target="unit-review"')}${btn("scrollTo", "重新挑戰測驗 ↓", 'data-target="unit-quiz"')}</div></div>`,
              "learning-next-step",
            )
          : section(
              "建議下一步",
              `<div class="learning-next-step"><p>本單元測驗全數答對，可以繼續下一個學習單元。</p>${link(nextCourse ? "courses/" + nextCourse.id : "courses", nextCourse ? "前往下一單元：" + nextCourse.title + " →" : "回到全部課程 →", true)}</div>`,
              "learning-next-step",
            )
        : "";
  const assessment = quiz
    ? `<form id="quizForm">${quiz.questions.map((q, i) => `<fieldset><legend>${i + 1}. ${e(q.prompt)}</legend>${q.options.map((v, j) => `<label><input required type="radio" name="q${i}" value="${j}"> ${e(v)}</label>`).join("")}</fieldset>`).join("")}<button class="primary">交卷</button></form>`
    : btn("quizStart", result ? "再練習一次" : "開始單元測驗");
  return `<p class="unit-breadcrumb"><a href="#courses">學習中心</a><span aria-hidden="true">›</span><span aria-current="page">${e(c.title)}</span></p><h1>${e(c.title)}</h1><p>${e(c.goal)}</p><div class="two course-unit-content">${card("基本教材", "<p>" + e(c.lesson) + "</p>" + courseDiagram(c))}${scenarioChallenge(s, c, t)}</div>${section("單元測驗", assessment, "unit-quiz")}${result ? section("最近一次結果", review(result), "unit-review") : ""}${nextStep}<div class="unit-next-step">${link("room/" + c.id, "進入 AI 互動教室 →", true)}</div>`;
}
function review(r) {
  return card(
    r.score + " / " + r.total + " 題正確",
    r.review
      .map(
        (q) => {
          const incorrect = q.selected !== q.correct;
          return `<details ${incorrect ? "open" : ""}><summary>${incorrect ? "待複習" : "答對"} · ${e(q.prompt)}</summary><p>你的作答：${e(q.options[q.selected])}<br>正解：${e(q.options[q.correct])}<br>${e(q.why)}</p></details>`;
        },
      )
      .join(""),
  );
}
export function room(s, c, ui) {
  const t = s.topics[c.id] || {},
    messages = s.messages.filter((m) => m.course === c.id),
    selected = ui.documentId ?? t.documentId ?? "";
  const opened = matchMedia("(min-width:951px)").matches ? "open" : "",
    hasScenario = s.scenarioMaterials.some((item) => item.courseId === c.id),
    chatOpen = hasScenario ? (ui.chatExpanded ? "open" : "") : "open";
  const bubble = (m) => {
    const guard =
      m.guardrail?.decision === "redirect"
        ? `<aside class="guardrail" role="note"><strong>為什麼這樣回</strong><p>${e(m.guardrail.reason)}</p><p class="muted">可以改問：${e(m.guardrail.focus)}</p></aside>`
        : "";
    return `<article class="bubble ${m.role === "user" ? "user" : ""}"><small>${m.role === "user" ? "你" : "AI 教師 · " + e(m.category || "教學")}</small>${e(m.text)}${guard}${(m.sources || []).map((h) => `<details><summary>教材來源 · ${e(h.name)} · ${e(h.location)}</summary><p>${e(h.text)}</p><small>${e(h.chunkId)}</small></details>`).join("")}</article>`;
  };
  return `<h1>AI 互動教室</h1><p>${s.mode === "Demo" ? "展示模式使用預寫教學流程與固定診斷規則。" : "Live AI 使用 Gemini，模型回答請配合來源查證。"}</p><div class="room"><details class="panel" ${opened}><summary>課程與角色</summary><label>學習主題<select id="course">${options(
    s.courses.map((v) => [v.id, v.title]),
    c.id,
  )}</select></label><label>學習模式<select id="learnMode">${options(
    [
      ["socratic", "蘇格拉底引導"],
      ["explain", "知識講解"],
      ["challenge", "情境挑戰"],
    ],
    ui.mode,
  )}</select></label><hr><p>${e(c.goal)}</p><p>已作答 ${t.attempts || 0} 次 · 已用提示 ${t.hints || 0} 次</p>${Object.values(
    s.roles,
  )
    .map(
      ([n, d]) =>
        `<details><summary>${e(n)}</summary><small>${e(d)}</small></details>`,
    )
    .join("")}</details>
 <div class="room-content"><details class="panel room-chat" ${chatOpen}><summary>${hasScenario ? "AI 教師延伸討論（可選）" : "AI 教師對話 · " + e(c.title)}</summary><p class="muted">${hasScenario ? "情境決策練習在學習中心的單元頁；這裡可追問計算、請提示或討論其他做法。" : ""}</p><div class="chat" aria-live="polite">${messages.length ? messages.map(bubble).join("") : hasScenario ? "<p>輸入問題即可開始延伸討論。</p>" : "<p>" + e(c.case) + "</p><p><strong>" + e(c.question) + "</strong></p>" + btn("start", "開始教學回合")}</div>
 <form id="chatForm"><label>你的想法<textarea name="text" rows="3" maxlength="1400" required placeholder="寫下你的推論或想查證的問題…"></textarea></label><div class="row"><button class="primary">送出</button>${btn("mic", "語音輸入", 'type="button"')}${btn("read", "朗讀回覆", 'type="button"')}${btn("stop", "停止朗讀", 'type="button"')}</div></form><hr><div class="actions">${Object.entries(
   s.actions,
 )
   .filter(([k]) => !["reply", "start"].includes(k))
   .map(([k, v]) => btn("learn", v, `data-action="${k}"`))
   .join(
     "",
   )}</div><hr><label>選用教材<select id="materialChoice"><option value="">僅用課程教材</option>${options(
   s.documents.map((d) => [d.id, d.name]),
   selected,
 )}</select></label><label><input id="askMaterial" type="checkbox" ${selected ? "checked" : ""}> 送出時查詢選取教材</label>${upload()}</section></div>
 <details class="panel" ${opened || t.tool ? "open" : ""}><summary>教學輔助與學習狀態</summary><p>Level ${t.level || 0} · ${e(s.levels[t.level || 0])}</p><p>${e(t.goal || c.goal)}</p><p>遷移驗證：${t.passedTransfer ? "已留下作答證據" : "尚待作答"}</p>${t.tool ? widget(t.tool) : '<p class="muted">選擇「請使用圖表說明」可在這裡操作模擬器。</p>'}</details></div>`;
}
const decisionDimensions = {data:"資料使用", risk:"風險辨識", limits:"目標與限制", tradeoff:"決策合理性"};
const decisionMarks = {"0":"0 · 未呈現","1":"1 · 部分呈現","2":"2 · 明確呈現",pending:"尚待確認",na:"不適用"};

function decisionFeedback(round, title, heading = "h4") {
  if (!round) return "";
  const {review} = round;
  const rows = Object.entries(decisionDimensions).map(([id, label]) => {
    const {mark, quote, basis, gap} = review.dimensions[id];
    return `<div><dt>${label} · ${e(decisionMarks[mark])}</dt><dd>${quote ? "<q>"+e(quote)+"</q><br>" : ""}${e(basis)}<br><small>可補充之處：${e(gap)}</small></dd></div>`;
  }).join("");
  return `<section class="panel decision-feedback" tabindex="-1" aria-label="${e(title)}"><${heading}>${e(title)}</${heading}>
    <p>${e(round.choice)}</p><p>你的理由：${e(round.reason)}</p>
    <small>信心自評：${round.confidence ?? "未填"} · ${round.mode === "Demo" ? "Demo 規則比對，未涵蓋的說法需要再確認" : "Live AI 引文評閱"}</small>
    <dl>${rows}</dl><p><strong>反思問題</strong>　${e(review.question)}</p>
    ${review.comparison ? "<p><strong>兩輪理由比較</strong>　"+e(review.comparison)+"</p>" : ""}</section>`;
}

function decisionHistory(attempts) {
  return attempts.slice().reverse().map(a => `<details class="panel"><summary>${e(a.title)} · ${a.retry ? "第二輪已提交" : "第一輪已提交"} · ${e(new Date((a.retry || a.decision).at).toLocaleString("zh-TW"))}</summary>
    ${decisionFeedback(a.decision, "第一輪推理證據", "h3")}${decisionFeedback(a.retry, "第二輪推理證據", "h3")}</details>`).join("") || "完成情境練習並提交理由後，即可回看推理證據。";
}

function scenarioChallenge(s, c, t) {
  const materials = s.scenarioMaterials.filter(
    (item) => item.courseId === c.id && item.practice,
  );
  if (!materials.length) return "";
  const result = (title, choice) =>
    choice
      ? `<div class="scenario-result"><strong>${e(title)}：${e(choice.label)}</strong><p>${e(choice.outcome)}</p><p><strong>想一想：</strong>${e(choice.reflection)}</p></div>`
      : "";
  const practiceCard = (material) => {
    const practice = material.practice,
      attempt = t.scenarioChallenges?.[material.id],
      reviews = s.decisionReviews?.find(a => a.id === attempt?.reviewId),
      firstChoice = practice.choices.find(
        (choice) => choice.id === attempt?.firstChoice,
      ),
      retryChoice = practice.retryChoices.find(
        (choice) => choice.id === attempt?.retryChoice,
      );
    const form = (stage, question, choices) =>
      `<form class="scenario-practice-form" data-scenario-form data-stage="${stage}" data-scenario-id="${e(material.id)}"><fieldset><legend>${e(question)}</legend>${choices
        .map(
          (choice, index) =>
            `<label class="scenario-choice"><input type="radio" name="choice" value="${e(choice.id)}" ${index === 0 ? "required" : ""}><span>${e(choice.label)}</span></label>`,
        )
        .join("")}</fieldset><label>${stage === "retry" ? "維持或改變決策的理由" : "決策理由"}（必填）<textarea name="reason" rows="3" required maxlength="1200"></textarea></label><label>信心程度（選填）<select name="confidence"><option value="">不填寫</option>${[1,2,3,4,5].map(n => `<option value="${n}">${n}${n === 1 ? " · 很低" : n === 5 ? " · 很高" : ""}</option>`).join("")}</select></label><button class="primary">確認我的選擇</button></form>`;
    const body =
      attempt?.phase === "retry"
        ? `${result("你的初次選擇", firstChoice)}${decisionFeedback(reviews?.decision, "第一輪推理證據")}<div class="scenario-retry-condition"><strong>條件改變</strong><p>${e(practice.retryScenario)}</p></div>${form("retry", practice.retryQuestion, practice.retryChoices)}`
        : attempt?.phase === "complete"
          ? `${result("你的初次選擇", firstChoice)}${decisionFeedback(reviews?.decision, "第一輪推理證據")}<div class="scenario-retry-condition"><strong>條件改變</strong><p>${e(practice.retryScenario)}</p></div>${result("條件改變後的選擇", retryChoice)}${decisionFeedback(reviews?.retry, "第二輪推理證據")}<p class="muted">完成兩輪判斷。情境結果是比較依據；真實決策仍需核對自己的條件與資料。</p><div class="row">${btn("scrollTo", "接著完成單元測驗 ↓", 'data-target="unit-quiz"')}${btn("scenarioReset", "重新挑戰情境", `data-scenario-id="${e(material.id)}"`)}</div>`
          : form("decision", practice.question, practice.choices);
    const titleId = "scenario-practice-" + material.id + "-title";
    return `<section class="scenario-practice" aria-labelledby="${e(titleId)}"><h3 id="${e(titleId)}">情境決策練習</h3><div class="scenario-callout"><strong>${e(material.title)}</strong><p>${e(material.scenario)}</p></div><dl class="scenario-facts">${material.facts.map((fact) => `<div><dt>${e(fact.label)}</dt><dd>${e(fact.value)}</dd></div>`).join("")}</dl><p>先選一個做法，看看可能的影響；再依改變後的條件重新判斷。</p>${body}</section>`;
  };
  return `<div class="scenario-practices">${materials.map(practiceCard).join("")}</div>`;
}
function upload() {
  return '<label>新增教材（最多 3 MiB）<input id="upload" type="file" accept=".pdf,.csv,.txt,.png,.jpg,.jpeg"></label><small>PDF 需有文字層。圖片理解需要 Live AI。</small>';
}
const libraryActivityTypes = {
  case_diagram: "案例圖解",
  scenario_choice: "情境判斷",
  data_chart: "資料圖表",
  error_finding: "找錯練習",
  true_false: "是非判斷",
  data_table: "資料表格",
  checklist_calc: "檢查清單與計算",
  checklist_case: "查核案例",
  classification: "分類練習",
};
function libraryTable(table) {
  return `<div class="material-table-wrap"><table class="material-table"><thead><tr>${table.headers.map((cell) => `<th scope="col">${e(cell)}</th>`).join("")}</tr></thead><tbody>${table.rows.map((row) => `<tr>${row.map((cell) => `<td>${e(cell)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
}
function libraryChart(data, title) {
  const series = data.series;
  if (
    !Array.isArray(series) ||
    !series.length ||
    series.some(
      (item) =>
        !Array.isArray(item.values) ||
        item.values.some((value) => !Number.isFinite(value)),
    )
  )
    throw Error(`「${title}」的圖表資料格式不正確。`);

  const xAxisStart = Number.isSafeInteger(data.x_axis_start)
    ? data.x_axis_start
    : 1;
  const labels = Array.isArray(data.x_axis)
    ? data.x_axis
    : series[0].values.map((_, index) => `第 ${index + xAxisStart} ${data.x_axis}`);
  if (series.some((item) => item.values.length !== labels.length))
    throw Error(`「${title}」的圖表標籤與數據筆數不一致。`);

  const description = series
    .map((item) => `${item.name}：${item.values.map(num).join("、")}`)
    .join("；");
  if (data.style === "bar") {
    const max = Math.max(1, ...series.flatMap((item) => item.values));
    const height = 28 + labels.length * 42;
    const bars = labels
      .map((label, index) => {
        const y = 20 + index * 42;
        return `<text x="4" y="${y + 15}">${e(label)}</text><rect class="material-bar-track" x="118" y="${y}" width="292" height="22" rx="4"/><rect class="material-bar-fill" x="118" y="${y}" width="${((series[0].values[index] / max) * 292).toFixed(2)}" height="22" rx="4"/><text x="418" y="${y + 15}">${num(series[0].values[index])}%</text>`;
      })
      .join("");
    return `<figure class="library-chart"><figcaption>${e(title)}</figcaption><svg class="material-chart material-bar-chart" viewBox="0 0 480 ${height}" role="img" aria-label="${e(title + "；" + description)}">${bars}</svg><p class="material-chart-axis">${e(series[0].name)}</p></figure>`;
  }
  if (data.style !== "line")
    throw Error(`「${title}」使用不支援的圖表類型。`);

  const values = series.flatMap((item) => item.values);
  const min = Math.min(0, ...values);
  const max = Math.max(1, ...values);
  const range = max - min || 1;
  const x = (index) => 70 + (index * 370) / Math.max(1, labels.length - 1);
  const y = (value) => 182 - ((value - min) / range) * 140;
  const colors = ["#527466", "#a75e32", "#61736a", "#a6432a"];
  const grid = [0, 0.5, 1]
    .map((fraction) => {
      const value = min + range * (1 - fraction);
      const yPosition = 32 + fraction * 140;
      return `<line class="material-chart-grid" x1="68" x2="450" y1="${yPosition}" y2="${yPosition}"/><text x="62" y="${yPosition + 4}" text-anchor="end">${num(value)}</text>`;
    })
    .join("");
  const lines = series
    .map((item, seriesIndex) => {
      const points = item.values
        .map((value, index) => `${x(index).toFixed(1)},${y(value).toFixed(1)}`)
        .join(" ");
      return `<polyline points="${points}" fill="none" stroke="${colors[seriesIndex % colors.length]}" stroke-width="3"/>`;
    })
    .join("");
  const startLabel = e(labels[0]),
    endLabel = e(labels.at(-1));
  const axisLabel = typeof data.x_axis === "string" ? e(data.x_axis) : "";
  const legend = series
    .map(
      (item, index) =>
        `<span class="material-series-${index % colors.length}"><i></i>${e(item.name)}</span>`,
    )
    .join("");
  return `<figure class="library-chart"><figcaption>${e(title)}</figcaption><svg class="material-chart material-line-chart" viewBox="0 0 480 220" role="img" aria-label="${e(title + "；" + description)}">${grid}<line class="material-chart-axis-line" x1="68" x2="68" y1="32" y2="182"/>${lines}<text x="70" y="204">${startLabel}</text><text x="440" y="204" text-anchor="end">${endLabel}</text><text x="255" y="218" text-anchor="middle">${axisLabel}</text></svg><div class="material-chart-legend">${legend}</div></figure>`;
}
function libraryActivity(material) {
  const type = libraryActivityTypes[material.type] || "教材活動";
  const questions = (material.questions || [])
    .map(
      (item) =>
        `<li><p>${e(item.q)}</p><details><summary>參考答案</summary><p>${e(item.a)}</p></details></li>`,
    )
    .join("");
  const items = (material.items || [])
    .map(
      (item) =>
        `<li><p>${e(item.text)}</p><details><summary>參考分類</summary><p>${e(item.answer)}</p></details></li>`,
    )
    .join("");
  return `<details class="library-activity"><summary><strong>${e(material.title)}</strong><small>${e(type)}</small></summary><div class="library-activity-content"><p>${e(material.content)}</p>${material.diagram ? `<pre class="material-diagram">${e(material.diagram)}</pre>` : ""}${material.table ? libraryTable(material.table) : ""}${material.chart ? libraryChart(material.chart, material.title) : ""}${questions ? `<section class="library-questions"><h4>練習題</h4><ol>${questions}</ol></section>` : ""}${items ? `<section class="library-questions"><h4>分類練習</h4><ol>${items}</ol></section>` : ""}</div></details>`;
}
function libraryVocabulary(vocabulary) {
  if (!vocabulary?.length) return "";
  return `<section class="library-vocabulary"><h4>核心詞彙</h4><dl>${vocabulary
    .map(
      (item) =>
        `<div class="library-vocabulary-item"><dt>${e(item.term)}<span class="library-vocabulary-english">${e(item.english)}</span></dt><dd><p>${e(item.definition)}</p>${item.example ? `<p class="library-vocabulary-example"><strong>例子：</strong>${e(item.example)}</p>` : ""}</dd></div>`,
    )
    .join("")}</dl></section>`;
}
function libraryFormulas(formulas) {
  if (!formulas?.length) return "";
  const formulaCards = formulas
    .map((formula) => {
      const symbols = formula.symbols
        .map(
          (item) =>
            `<div><dt>${e(item.symbol)}</dt><dd>${e(item.meaning)}</dd></div>`,
        )
        .join("");
      return `<article class="library-formula"><h5>${e(formula.title)}</h5><p class="library-formula-expression"><strong>公式：</strong><code>${e(formula.expression)}</code></p><div class="library-formula-symbols"><h6>符號說明</h6><dl>${symbols}</dl></div><p class="library-formula-example"><strong>計算例子：</strong>${e(formula.example)}</p></article>`;
    })
    .join("");
  return `<section class="library-formulas"><h4>公式與計算</h4><div class="library-formula-list">${formulaCards}</div></section>`;
}
function builtinMaterials(s) {
  return card(
    "六個單元教材",
    '<p>從中英詞彙與白話解釋入門，再看公式、符號和計算例子，最後透過教材活動練習。</p><div class="material-list">' +
    s.libraryMaterials
      .map((course, index) => {
        const activities = (course.materials || [])
          .map(libraryActivity)
          .join("");
        return `<details class="material-item"><summary><span class="material-number">${String(index + 1).padStart(2, "0")}</span><span class="material-title"><strong>${e(course.title)}</strong><small>${e(course.goal)}</small></span></summary><div class="material-content"><p>${e(course.lesson)}</p>${libraryVocabulary(course.vocabulary)}${libraryFormulas(course.formulas)}${activities ? `<div class="library-activities"><h4>教材活動</h4>${activities}</div>` : ""}</div></details>`;
      })
      .join("") +
    "</div>",
  );
}
export function library(s) {
  const documents = s.documents.length
    ? `<h3>已上傳教材 <span class="tag">${s.documents.length} 份</span></h3><div class="uploaded-grid">` +
      s.documents
        .map((d) => {
          const started = s.messages.some(
            (message) =>
              message.course === "doc-" + d.id && message.role === "tutor",
          );
          return `<article class="card uploaded-card"><div class="uploaded-card-heading"><div><small>${e(d.status)}</small><h4>${e(d.name)}</h4></div><span class="tag">${d.count} 個片段</span></div><div class="uploaded-preview"><strong>內容預覽</strong><p>${e(d.preview)}</p></div><div class="actions material-actions" data-doc="${d.id}">${btn("docTopic", started ? "繼續教材引導" : "開始教材引導", 'class="primary"')}${btn("preview", "檢視片段")}${btn("useDoc", "帶入教室")}${btn("deleteDoc", "刪除")}</div></article>`;
        })
        .join("") +
      "</div>"
    : '<div class="upload-empty"><h3>還沒有上傳教材</h3><p>上傳後，文件會列在這裡。你可以預覽解析片段、建立專屬學習主題，或帶到教室查證。</p></div>';
  return `<h1>教材知識庫</h1><p>瀏覽六個單元的內建教材，或上傳自己的教材供 AI 引導與查詢。</p>${section("內建教材", builtinMaterials(s))}${section("我的上傳教材", `<div class="upload-panel"><div><h3>新增自己的教材</h3><p>支援 PDF、CSV、TXT 與圖片，單檔最多 3 MiB。PDF 需要文字層；圖片理解需要 Live AI。</p></div><div>${upload()}</div></div>${documents}`)}<div id="preview"></div>`;
}
function hallucinationChecks(s) {
  const checks = (s.results || [])
    .filter((r) => r.kind === "hallucination-check")
    .slice()
    .reverse();
  const formHtml = `<form id="hallucinationForm"><label>輸入想查核的理財敘述<textarea name="text" rows="3" required placeholder="例如：這檔高股息 ETF 穩賺不賠、年化 12%，趕快買進！"></textarea></label><button class="primary">查核敘述</button></form>`;
  if (!checks.length) {
    return formHtml + "<p>尚未執行理財敘述查核。</p>";
  }
  const itemsHtml = checks
    .map((item) => {
      const res = item.result || {};
      const flagsHtml = (res.flags || []).length
        ? "<ul>" +
          (res.flags || [])
            .map(
              (f) =>
                `<li><strong>${e(f.category)}</strong>（${e(f.excerpt)}）：${e(f.reason)}</li>`,
            )
            .join("") +
          "</ul>"
        : "<p>未偵測到高／中風險關鍵字。</p>";
      const checklistHtml =
        "<ul>" +
        (res.verificationChecklist || [])
          .map(
            (c) =>
              `<li><strong>${e(c.source)}</strong> — ${e(c.target)}</li>`,
          )
          .join("") +
        "</ul>";
      return `<article class="card"><h3>風險等級：${e(res.riskLevel || "")}</h3><p><strong>待查敘述：</strong>${e(item.claim || "")}</p><h4>可疑訊號</h4>${flagsHtml}<h4>查核清單</h4>${checklistHtml}<p><small>${e(res.disclaimer || "")}</small></p></article>`;
    })
    .join("");
  return formHtml + '<div class="grid">' + itemsHtml + "</div>";
}
export function lab(s, id) {
  if (id === "check")
    return `<h1>互動實驗室</h1><p>依來源、期間與計算口徑檢查一則金融敘述。</p>${section("理財敘述查核", hallucinationChecks(s))}${link("lab/compound", "前往互動模擬器")}`;
  return `<h1>互動實驗室</h1><p>調整假設，觀察計算結果；適用時會以圖表呈現。所有數字皆為教育模擬。</p><div class="row">${Object.entries(
    tools,
  )
    .map(([k, v]) => link("lab/" + k, v.name, id === k))
    .join("")}</div><div class="section panel">${widget(id)}</div>${section("理財敘述幻覺查核", hallucinationChecks(s))}`;
}
export function history(s) {
  const done = [
      ...new Set(
        s.results.filter((r) => r.review && r.score === r.total).map((r) => r.title),
      ),
    ],
    ts = Object.values(s.topics),
    ev = ts.flatMap((t) => t.evidence).filter((x) => x.independent),
    hints = ts.reduce((a, t) => a + t.hints, 0);
  return `<h1>學習歷程</h1><p>此匿名階段 · ${e(s.storage)} · 學習時間依可見學習頁面的活動心跳累計。</p><div class="grid">${[
    ["完成單元（測驗全對）", done.join("、") || "尚無"],
    [
      "學習時間",
      Math.floor(s.seconds / 60) + " 分 " + (s.seconds % 60) + " 秒",
    ],
    [
      "獨立作答符合規則證據",
      ev.filter((x) => x.verdict === "supported").length +
        " / " +
        ev.length +
        " 次",
    ],
    ["提示使用", hints + " 次"],
  ]
    .map(([n, v]) => card(n, '<div class="metric">' + e(v) + "</div>"))
    .join(
      "",
    )}</div>${section("學習回饋", "<p>" + e(s.feedback || "尚無回饋。完成作答後可產生個人回饋。") + "</p>" + btn("feedback", "依紀錄產生回饋"))}${section(
    "間隔複習計畫",
      btn("retentionPlan", "依目前紀錄安排複習") +
        (s.retentionPlans && s.retentionPlans.length
      ? s.retentionPlans
          .slice()
          .reverse()
          .map(
            (p) =>
              "<article class=\"card\"><h3>" +
              e(p.weakConcept) +
              "</h3><p><strong>複習目標：</strong>" +
              e(p.reviewGoal) +
              "</p><p>" +
              e(p.prompt) +
              "</p><p><strong>提示：</strong>" +
              e(p.hint) +
              "</p><p><strong>新情境：</strong>" +
              e(p.transferScenario) +
              "</p><p><strong>下次複習：</strong>" +
              e(p.nextReviewAt) +
              "</p><p><strong>完成標準：</strong>" +
              e(p.completionCriteria) +
              "</p></article>",
          )
          .join("")
      : "<p>完成作答或測驗後，可依目前證據安排複習。</p>"),
  )}${section(
    "待釐清的概念",
    ts
      .flatMap((t) => t.misconceptions)
      .map((v) => "<p>" + e(v) + "</p>")
      .join("") || "尚無辨識到的迷思。",
  )}${section(
    "歷次測驗",
    s.results
      .filter((r) => r.review)
      .slice()
      .reverse()
      .map((r) => "<h3>" + e(r.title) + "</h3>" + review(r))
      .join("") || "尚無測驗結果。",
  )}${section("決策反思紀錄", decisionHistory(s.decisionReviews || []))}${section("過往對話", s.messages.length ? "<details><summary>檢視 " + s.messages.length + " 則訊息</summary>" + s.messages.map((m) => "<p>" + e(m.role === "user" ? "你" : "教師") + " · " + e(m.text) + "</p>").join("") + "</details>" : "尚無對話。")}${section(
    "活動紀錄",
    s.events
      .slice()
      .reverse()
      .map(
        (v) =>
          "<p>" +
          e(new Date(v.at).toLocaleString("zh-TW")) +
          " · " +
          e(v.kind) +
          " · " +
          e(v.detail) +
          "</p>",
      )
      .join("") || "尚無學習活動。",
  )}`;
}
function logs(rows) {
  return rows.length
    ? rows
        .slice()
        .reverse()
        .map(
          (r) =>
            `<details><summary>${e(r.agentId)} · ${e(r.task)} · ${e(r.status)}</summary><p>${e(r.startedAt)} · ${r.durationMs} ms · ${e(r.skillId || "狀態機")}<br>${e(r.summary)}<br>Session ${e(r.sessionId)}</p></details>`,
        )
        .join("")
    : "尚無執行紀錄。";
}
function decisionSkillCard(state, skill) {
  const author = skill.developer ? ` · 開發者：${e(skill.developer)}` : "";
  const runs = state.skillRuns.filter((run) => run.skillId === skill.id);
  return card(skill.displayName || skill.id,
    `<p>${e(skill.description)}</p>
     <small>執行角色：${e(state.roles[skill.agentId][0])}${author}</small>
     <details><summary>角色與工作流程</summary><p class="preview">${e(skill.instructions)}</p></details>
     <details><summary>此技能的執行紀錄（${runs.length}）</summary>${logs(runs)}</details>`
  );
}

function architectureMap() {
  const stages = [
    ["瀏覽器", "七頁教室、圖表與語音操作"],
    ["Flask API", "辨識匿名階段、檢查輸入"],
    ["教學協調員", "根據作答與需求選取角色"],
    ["Agent 與 Skill", "檢索、評量、視覺化或 Gemini 回覆"],
    ["持久化", "保存對話、評量與執行紀錄"],
  ];
  return (
    '<ol class="architecture" aria-label="系統架構圖">' +
    stages
      .map(
        ([name, detail]) =>
          "<li><strong>" + name + "</strong><small>" + detail + "</small></li>",
      )
      .join("") +
    "</ol>"
  );
}
export function about(s) {
  return `<h1>系統介紹</h1>${section("從學員的問題開始", '<p>初學者需要理解計息、風險與證據。設計由觀察需求、界定問題、提出解法、製作原型，循環到任務測試。組員可用「先答、再提示、換題驗證」觀察學員獨立解題的情形。問卷數據與成果截圖待補。</p><a href="/references/design-thinking.md">閱讀 Design Thinking 設計紀錄</a>')}${section("系統架構與多智能體流程", architectureMap() + '<div class="card"><p>教材檔案 → 解析文字或圖片 → 標記位置與切分 → 關鍵字索引 → 引用命中片段 → 教學對話</p><p>Demo 使用規則，Live AI 經過伺服器端 Gemini Adapter 產生 JSON，通過 Schema 驗證才回傳。</p><a href="/references/architecture.md">檢視 Mermaid 架構與流程原始圖</a></div><div class="grid section">' + roleCards(s) + "</div>")}${section("教育理論與資料來源", '<p>鷹架對應 Wood 等人的教學協助，多媒體學習對應圖文並列，PISA 對應金融情境判讀。Bastani 等人的研究提醒須觀察獨立作答；Lewis 等人的研究支持用檢索資料輔助生成。金融聊天機器人先導研究提供觀察設計的參照。</p><a href="/references/theory-and-references.md">六篇文獻、教材來源與設計對照</a>')}${section("Skills Center", '<div class="grid">' + s.skills.map((sk) => sk.id === "financial-decision-review" ? decisionSkillCard(s, sk) : card(sk.id, "<p>" + e(sk.description) + "</p><small>執行角色：" + e(s.roles[sk.agentId][0]) + (sk.developer ? " · 開發者：" + e(sk.developer) : ' · 組員貢獻待補') + '</small><details><summary>角色與工作流程</summary><p class="preview">' + e(sk.instructions) + "</p></details>")).join("") + "</div>")}${section("開發與維運 Skills", '<p>以下 skill 供開發與驗收使用，不會進入教學路由，也不會出現在 Agent 或 Skill 執行紀錄。</p><div class="grid">' + devSkillCards(s) + "</div>")}${section("無障礙與包容性", '<p>網站以 WCAG 2.2 AA 為目標，持續檢查鍵盤操作、對比、縮放與螢幕閱讀器流程；目前仍有人工與輔助技術驗證的限制。</p><a href="/references/accessibility.md">閱讀無障礙聲明與檢查方式</a>')}${section("Agent Run Log", logs(s.runs))}${section("Skill 執行紀錄", logs(s.skillRuns))}${section("組員與貢獻", '<p>莊維仁、郭雅芳、李科翰、許安杰。許安杰：已完成 finance-hallucination-check（理財敘述幻覺查核：含 coach/hallucination.py、/api/hallucination-check、output.schema.json 驗證與互動實驗室介面）。郭雅芳：負責 financial-scenario，設計新手理財案例、提問引導、遷移題與個人化回饋；並負責 budget-cash-flow-coach，引導辨別收入、支出、結餘與預算優先順序。莊維仁、李科翰：個別 Skill 貢獻待組員確認。</p><a href="/references/skill-contributions.md">貢獻登錄與修改指引</a>')}${section("系統限制與下一步", '<p>中文關鍵字檢索可能漏掉同義詞，規則式診斷也可能誤判。尚無即時股價、掃描 PDF OCR 或經實證的學習成效。下一版可加入教材審核、語意檢索和延宕測驗。</p><a href="/references/testing.md">驗收紀錄</a>')}`;
}
