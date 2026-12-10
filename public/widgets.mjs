import { tools, simulate } from "./finance.mjs";
export const esc = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
export const num = (n) =>
  new Intl.NumberFormat("zh-TW", { maximumFractionDigits: 2 }).format(n);
export function chart(result, names, hero = false) {
  const { points, axis } = result,
    values = points.flat();
  const min = Math.min(...values),
    max = Math.max(...values),
    range = max - min || 1;
  const x = (i) => 92 + (i * 356) / (points.length - 1),
    y = (v) => 160 - ((v - min) / range) * 120;
  const lines = [0, 1].map((j) =>
    points.map((p, i) => x(i).toFixed(1) + "," + y(p[j]).toFixed(1)).join(" "),
  );
  const colors = hero ? ["#527466", "#a75e32"] : ["#61736a", "#a6432a"];
  const tick = [0, 0.5, 1]
    .map(
      (f) =>
        `<line class="chart-gridline" x1="92" x2="448" y1="${40 + f * 120}" y2="${40 + f * 120}"/><text x="84" text-anchor="end" y="${44 + f * 120}">${num(min + range * (1 - f))}</text>`,
    )
    .join("");
  const axes =
    '<line class="chart-axis" x1="92" x2="92" y1="40" y2="160"/><line class="chart-axis" x1="92" x2="448" y1="160" y2="160"/>';
  const series = lines
    .map(
      (line, j) =>
        `<polyline points="${line}" fill="none" stroke="${colors[j]}" stroke-width="4" ${j === 0 ? 'stroke-dasharray="9 5"' : ""}/>${[0, points.length - 1]
          .map(
            (i) =>
              `<circle cx="${x(i)}" cy="${y(points[i][j])}" r="5" fill="${colors[j]}" stroke="white" stroke-width="2"/>`,
          )
          .join("")}`,
    )
    .join("");
  return `<div class="chart-display"><p class="chart-caption">變化趨勢圖</p><svg class="chart" viewBox="0 0 480 220" role="img" aria-label="${esc(names.join("與") + "。" + axis + "。末值 " + points.at(-1).map(num).join("、"))}">${tick}${axes}${series}<text x="270" y="198" text-anchor="middle">${esc(axis)}</text></svg><div class="chart-legend">${names
    .map(
      (name, i) =>
        `<span class="${hero ? "hero-" : ""}series-${i === 0 ? "one" : "two"}">${i === 0 ? '<i class="dashed"></i>' : "<i></i>"}${esc(name)}</span>`,
    )
    .join("")}</div></div>`;
}
export function widget(id) {
  const spec = tools[id];
  return `<section class="chartbox" data-widget="${id}"><h3>${spec.name}</h3><p class="muted">教育模擬 · 假設數值</p>${spec.fields.map(([label, v, min, max]) => `<label>${label}<input type="number" step="any" min="${min}" max="${max}" value="${v}"></label>`).join("")}<div data-output aria-live="polite"></div><details><summary>公式與假設</summary><p>${spec.formula}</p><p>${spec.assumption}</p></details><p>${spec.question}</p></section>`;
}
function barChart(title, items, unit) {
  const max = Math.max(1, ...items.map((item) => item.value));
  const description = items
    .map(
      (item) =>
        `${item.label} ${num(item.value)} ${unit}${item.detail ? "，" + item.detail : ""}`,
    )
    .join("；");
  return `<div class="chart-display bar-chart" role="img" aria-label="${esc(title + "；" + description)}"><p class="chart-caption">${esc(title)}</p><div class="bar-chart-axis"><span>0 ${esc(unit)}</span><span>${num(max)} ${esc(unit)}</span></div>${items
    .map((item) => {
      const width = Math.max(0, (item.value / max) * 100);
      return `<div class="bar-row" data-kind="${item.kind || "default"}"><div class="bar-row-heading"><strong>${esc(item.label)}</strong><span>${num(item.value)} ${esc(unit)}${item.detail ? " · " + esc(item.detail) : ""}</span></div><svg class="bar-track" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true"><rect class="bar-track-base" x="0" y="0" width="100" height="10" rx="5"/><rect class="bar-fill" x="0" y="0" width="${width.toFixed(2)}" height="10" rx="5"/></svg></div>`;
    })
    .join("")}</div>`;
}
export function draw(box) {
  const id = box.dataset.widget;
  const out = box.querySelector("[data-output]");
  try {
    const values = [...box.querySelectorAll("input")].map((e) => e.valueAsNumber),
      result = simulate(id, values);
    if (id === "budget") {
      const label = result.value >= 0 ? "可安排結餘" : "收支缺口";
      out.innerHTML = `<div class="metric">${label} ${num(Math.abs(result.value))} 元</div><small>${num(values[0])} − ${num(values[1])} − ${num(values[2])} − ${num(values[3])} = ${num(result.value)} 元</small>${barChart("月收入與支出項目", [{ label: "月收入", value: values[0], kind: "income" }, { label: "固定支出", value: values[1] }, { label: "其他支出", value: values[2] }, { label: "突發支出", value: values[3] }], "元")}`;
      return;
    }
    if (id === "risk") {
      out.innerHTML = `<div class="metric">${result.note} ${num(result.value)} 元</div><small>加權期望報酬 ${num(result.expectedReturn)}%</small>${barChart("不同情境的期末金額", result.outcomes.map((outcome) => ({ label: outcome.label, value: outcome.amount, detail: "機率 " + num(outcome.probability) + "%" })), "元")}<p class="diagram-note">期望值是依機率計算的平均，不代表單次結果。</p>`;
      return;
    }
    out.innerHTML = `<div class="metric">${num(result.value)} ${result.unit}</div><small>${result.note}</small>${chart(result, tools[id].series)}`;
  } catch (e) {
    out.textContent = e.message;
  }
}
