let state = {
  payload: null,
  signMatrix: null,
  result: null,
};

let recalcTimer = null;

const PALETTE = [
  "#2563eb", "#dc2626", "#16a34a", "#d97706",
  "#7c3aed", "#0891b2", "#db2777", "#4b5563"
];

document.addEventListener("DOMContentLoaded", async () => {
  setupTabs();
  setupButtons();
  await initModel(true);
});

function scheduleRecalculate() {
  if (recalcTimer) clearTimeout(recalcTimer);
  recalcTimer = setTimeout(() => {
    recalculate();
  }, 220);
}

function setupTabs() {
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      const target = document.getElementById(btn.dataset.tab);
      if (target) target.classList.add("active");

      if (btn.dataset.tab === "tab-results" && state.result) {
        renderResults(state.result);
      }
    });
  });
}

function setupButtons() {
  document.getElementById("btn-reset").addEventListener("click", () => initModel());
  document.getElementById("btn-random").addEventListener("click", () => randomizeInputs());
  document.getElementById("btn-export-csv").addEventListener("click", () => exportCsv());

  document.getElementById("btn-demo").onclick = () => initModel(true);
  document.getElementById("auto-scale").onchange = () => {
    if (state.result) renderResults(state.result);
  };
  const toggleBtn = document.getElementById("btn-toggle-funcs");
  toggleBtn.addEventListener("click", () => {
    const wrap = document.getElementById("functions-wrapper");
    const hidden = wrap.style.display === "none";
    wrap.style.display = hidden ? "block" : "none";
    toggleBtn.textContent = hidden ? "Свернуть" : "Развернуть";
  });


}

const hiddenSeries = new Set();
let revision = 0;
async function initModel(demo = false) {
  clearTimeout(recalcTimer);
  const request = ++revision;
  const res = await fetch(demo ? "/api/demo" : "/api/init");
  const data = await res.json();
  if (request !== revision) return;
  hiddenSeries.clear();
  document.getElementById("scenario-note").textContent = demo
    ? "Основа расчёта — нелинейный учебный пример. Параметры условные. Кнопка «Исходный пример» вернёт прежние данные."
    : "Основа расчёта — исходный пример.";
  state.payload = data.payload;
  state.signMatrix = data.sign_matrix;
  state.result = data.result;

  renderInputs();
  renderSignMatrix(state.signMatrix);
  renderResults(state.result);
  renderEquations(state.result.explanations);
}

async function recalculate() {
  if (!state.payload) return;
  const request = ++revision;
  const res = await fetch("/api/calculate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(state.payload),
  });
  const data = await res.json();
  if (request !== revision) return;
  state.result = data.result;
  renderResults(state.result);
  renderEquations(state.result.explanations);
}

function randomizeInputs() {
  if (!state.payload) return;
  state.payload.indicators.forEach((ind, idx) => {
    if (idx === 0) {
      ind.value = Math.round((0.55 + Math.random() * 0.28) * 100) / 100;
    } else if (idx === 1 || idx === 11) {
      ind.value = Math.round((0.45 + Math.random() * 0.32) * 100) / 100;
    } else if (idx === 3 || idx === 6 || idx === 7 || idx === 9 || idx === 10) {
      ind.value = Math.round((0.20 + Math.random() * 0.28) * 100) / 100;
    } else {
      ind.value = Math.round((0.26 + Math.random() * 0.36) * 100) / 100;
    }
  });
  state.payload.perturbations.forEach((p) => {
    p.m = Math.round((5.0 + Math.random() * 4.5) * 100) / 100;
    p.b = Math.round((0.4 + Math.random() * 1.0) * 100) / 100;
    p.g = Math.round((0.6 + Math.random() * 1.4) * 100) / 100;
  });
  renderInputs();
  recalculate();
}

async function exportCsv() {
  if (!state.payload) return;
  const res = await fetch("/api/export-csv", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(state.payload),
  });
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "simulation_results.csv";
  a.click();
  URL.revokeObjectURL(url);
}

function renderInputs() {
  // 1. Показатели K1..K15
  const indContainer = document.getElementById("indicators-list");
  indContainer.innerHTML = "";
  state.payload.indicators.forEach((ind, idx) => {
    const row = document.createElement("div");
    row.className = "indicator-row";
    row.innerHTML = `
      <div>
        <div class="ind-code">K<sub>${idx + 1}</sub></div>
        <div class="ind-name">${ind.name}</div>
      </div>
      <input class="num-input" type="number" step="0.01" min="0" max="1" value="${ind.value}" />
    `;
    row.querySelector("input").addEventListener("input", (e) => {
      let v = parseFloat(e.target.value);
      if (Number.isNaN(v)) v = 0;
      v = Math.max(0, Math.min(1, v));
      ind.value = v;
      scheduleRecalculate();
    });
    row.querySelector("input").addEventListener("change", (e) => {
      let v = parseFloat(e.target.value);
      if (Number.isNaN(v)) v = 0;
      v = Math.max(0, Math.min(1, v));
      e.target.value = v;
      ind.value = v;
      recalculate();
    });
    indContainer.appendChild(row);
  });

  // 2. Внешние возмущения R1..R4
  const pertContainer = document.getElementById("perturbations-list");
  pertContainer.innerHTML = "";
  state.payload.perturbations.forEach((p, idx) => {
    const card = document.createElement("div");
    card.className = "pert-card";
    card.innerHTML = `
      <div class="pert-title">R<sub>${idx + 1}</sub>(t)</div>
      <div class="pert-desc">${p.name}</div>
      <div class="pert-formula-preview">R<sub>${idx + 1}</sub>(t) = (m + b·t + g·sin(ω·t + φ)) / 100</div>
      <div class="pert-inputs-line">
        <span>R<sub>${idx + 1}</sub>(t) = (</span>
        <input class="num-input tiny" data-field="m" type="number" step="0.1" value="${p.m}" />
        <span>+</span>
        <input class="num-input tiny" data-field="b" type="number" step="0.1" value="${p.b}" />
        <span>· t +</span>
        <input class="num-input tiny" data-field="g" type="number" step="0.1" value="${p.g}" />
        <span>· sin(</span>
        <input class="num-input tiny" data-field="w" type="number" step="0.1" value="${p.w}" />
        <span>· t +</span>
        <input class="num-input tiny" data-field="phi" type="number" step="0.05" value="${p.phi}" />
        <span>) ) / 100</span>
      </div>
    `;
    card.querySelectorAll("input").forEach((inp) => {
      inp.addEventListener("input", (e) => {
        const field = e.target.dataset.field;
        p[field] = parseFloat(e.target.value) || 0;
        scheduleRecalculate();
      });
      inp.addEventListener("change", (e) => {
        const field = e.target.dataset.field;
        p[field] = parseFloat(e.target.value) || 0;
        recalculate();
      });
    });
    pertContainer.appendChild(card);
  });

  // 3. Коэффициенты функций f1..f55
  const funcContainer = document.getElementById("functions-list");
  funcContainer.innerHTML = "";
  state.payload.functions.forEach((fn) => {
    const row = document.createElement("div");
    row.className = "func-row";
    row.innerHTML = `
      <span class="func-label">f<sub>${fn.index}</sub>(K<sub>${fn.k_arg}</sub>) =</span>
      <input class="num-input tiny" data-coeff="a" type="number" step="0.01" value="${fn.a}" />
      <span>· K<sub>${fn.k_arg}</sub>³ +</span>
      <input class="num-input tiny" data-coeff="b" type="number" step="0.01" value="${fn.b}" />
      <span>· K<sub>${fn.k_arg}</sub>² +</span>
      <input class="num-input tiny" data-coeff="c" type="number" step="0.01" value="${fn.c}" />
      <span>· K<sub>${fn.k_arg}</sub> +</span>
      <input class="num-input tiny" data-coeff="d" type="number" step="0.01" value="${fn.d}" />
    `;
    row.querySelectorAll("input").forEach((inp) => {
      inp.addEventListener("input", (e) => {
        const coeff = e.target.dataset.coeff;
        fn[coeff] = parseFloat(e.target.value) || 0;
        scheduleRecalculate();
      });
      inp.addEventListener("change", (e) => {
        const coeff = e.target.dataset.coeff;
        fn[coeff] = parseFloat(e.target.value) || 0;
        recalculate();
      });
    });
    funcContainer.appendChild(row);
  });
}

function renderSignMatrix(sm) {
  const statusEl = document.getElementById("matrix-status");
  statusEl.textContent = `${sm.valid ? "Проверка матрицы пройдена" : "Обнаружено противоречие"} · Размер: ${sm.rows} × ${sm.cols}`;

  const table = document.getElementById("sign-matrix-table");
  let html = "<thead><tr><th>Цель</th>";
  sm.col_labels.forEach((col) => {
    html += `<th>${col}</th>`;
  });
  html += "</tr></thead><tbody>";

  sm.matrix.forEach((row, rIdx) => {
    html += `<tr><td class="row-head">${sm.row_labels[rIdx]}</td>`;
    row.forEach((val) => {
      const cls = val === 1 ? "cell-pos" : val === -1 ? "cell-neg" : "cell-zero";
      const txt = val === 1 ? "+1" : val === -1 ? "-1" : "0";
      html += `<td class="${cls}">${txt}</td>`;
    });
    html += "</tr>";
  });
  html += "</tbody>";
  table.innerHTML = html;
}

function renderResults(result) {
  drawLineChart("chart-k1-k8", result.t, result.series.slice(0, 8));
  drawLineChart("chart-k9-k15", result.t, result.series.slice(8, 15));
  renderRadars(result.radars);


}

/**
 * Отрисовывает на Canvas обозначение с настоящим нижним индексом, например "→ K" + индекс "12".
 */
function drawIndexedLabel(ctx, prefix, baseChar, indexStr, x, y, fontSize, alignCenter = false) {
  const mainFont = `bold ${fontSize}px sans-serif`;
  const subFont = `bold ${Math.max(8, Math.round(fontSize * 0.72))}px sans-serif`;

  ctx.font = mainFont;
  const wPrefix = ctx.measureText(prefix + baseChar).width;
  ctx.font = subFont;
  const wSub = ctx.measureText(indexStr).width;
  const totalW = wPrefix + wSub;

  const startX = alignCenter ? x - totalW / 2 : x;
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";

  ctx.font = mainFont;
  ctx.fillText(prefix + baseChar, startX, y);

  ctx.font = subFont;
  ctx.fillText(indexStr, startX + wPrefix, y + Math.round(fontSize * 0.28));
}

/**
 * Раздвигает вертикальные координаты подписей (сверху вниз и снизу вверх)
 * с минимальным интервалом minGap, чтобы соседние подписи никогда не накладывались.
 */
function resolveLabelCollisions(items, minGap, minY, maxY) {
  if (!items.length) return;
  items.sort((a, b) => a.targetY - b.targetY);

  items[0].y = Math.max(minY, Math.min(maxY, items[0].targetY));
  for (let i = 1; i < items.length; i++) {
    items[i].y = Math.max(items[i].targetY, items[i - 1].y + minGap);
  }

  // Если нижняя подпись вышла за maxY, сдвигаем группу вверх
  if (items[items.length - 1].y > maxY) {
    items[items.length - 1].y = maxY;
    for (let i = items.length - 2; i >= 0; i--) {
      items[i].y = Math.min(items[i].y, items[i + 1].y - minGap);
    }
    if (items[0].y < minY) {
      items[0].y = minY;
      for (let i = 1; i < items.length; i++) {
        items[i].y = Math.max(items[i].y, items[i - 1].y + minGap);
      }
    }
  }
}

function drawLineChart(canvasId, tArr, seriesList) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const W = canvas.width;
  const H = canvas.height;
  ctx.clearRect(0, 0, W, H);

  let low = 0, high = 1;
  if (document.getElementById("auto-scale").checked) {
    let min = Infinity, max = -Infinity;
    for (const s of seriesList) if (!hiddenSeries.has(s.id)) {
      for (const v of s.values) { min = Math.min(min,v); max = Math.max(max,v); }
    }
    const margin = Math.max(0.01, (max-min)*0.08);
    low = Math.max(0,min-margin);
    high = Math.min(1,max+margin);
  }
  const padL = 74;
  const padR = 82;
  const padT = 22;
  const padB = 42;
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;

  ctx.strokeStyle = "#e2e8f0";
  ctx.lineWidth = 1;
  ctx.font = "11px sans-serif";
  ctx.fillStyle = "#64748b";

  for (let step = 0; step <= 10; step++) {
    const val = step / 10;
    const y = padT + plotH - val * plotH;
    ctx.beginPath();
    ctx.moveTo(padL, y);
    ctx.lineTo(padL + plotW, y);
    ctx.stroke();

    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    ctx.fillText((low + val*(high-low)).toFixed(3).replace(".", ","), padL - 8, y);
  }

  for (let step = 0; step <= 10; step++) {
    const tVal = step / 10;
    const x = padL + tVal * plotW;
    ctx.beginPath();
    ctx.moveTo(x, padT);
    ctx.lineTo(x, padT + plotH);
    ctx.stroke();

    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    ctx.fillText(tVal.toFixed(1), x, padT + plotH + 8);
  }

  ctx.save();
  ctx.translate(16, padT + plotH / 2);
  ctx.rotate(-Math.PI / 2);
  ctx.textAlign = "center";
  ctx.fillStyle = "#475569";
  ctx.fillText("Значение показателя", 0, 0);
  ctx.restore();

  ctx.textAlign = "center";
  ctx.fillStyle = "#475569";
  ctx.fillText("Время t (T = 1.000)", padL + plotW / 2, H - 14);

  const labelItems = [];
  seriesList.forEach((s, idx) => {
    if (hiddenSeries.has(s.id)) return;
    const color = PALETTE[idx % PALETTE.length];
    ctx.strokeStyle = color;
    ctx.lineWidth = 2.5;
    ctx.lineJoin = "round";
    ctx.beginPath();

    s.values.forEach((v, i) => {
      const clampedV = Math.max(0, Math.min(1, v));
      const x = padL + (tArr[i] || 0) * plotW;
      const y = padT + plotH - (clampedV-low)/(high-low) * plotH;
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.stroke();

    const lastVal = Math.max(0, Math.min(1, s.values[s.values.length - 1]));
    const rawY = padT + plotH - (lastVal-low)/(high-low) * plotH;
    labelItems.push({
      id: s.id,
      color,
      targetY: rawY,
      y: rawY,
    });
  });

  resolveLabelCollisions(labelItems, 17, padT + 6, padT + plotH - 4);

  labelItems.forEach((item) => {
    // Если подпись была сдвинута относительно конца кривой, рисуем тонкую выносную линию
    if (Math.abs(item.y - item.targetY) > 2) {
      ctx.save();
      ctx.strokeStyle = item.color;
      ctx.globalAlpha = 0.55;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(padL + plotW + 1, item.targetY);
      ctx.lineTo(padL + plotW + 6, item.y);
      ctx.stroke();
      ctx.restore();
    }

    ctx.fillStyle = item.color;
    const numPart = item.id.replace("K", "");
    drawIndexedLabel(ctx, "→ ", "K", numPart, padL + plotW + 7, item.y, 11, false);
  });
}

function renderRadars(radars) {
  const grid = document.getElementById("radars-grid");
  grid.innerHTML = "";
  state.payload.indicators.forEach((ind,i) => {
    if (!Number.isFinite(ind.limit) || (ind.autoLimit && ind.limitVersion !== revision)) {
      const maximum = Math.max(...state.result.series[i].values);
      ind.limit = Math.min(1, Math.ceil((maximum + (1-maximum)*(0.18 + Math.random()*0.32))*1000)/1000);
      ind.autoLimit = true;
      ind.limitVersion = revision;
    }
  });
  radars.forEach((r, idx) => {
    const card = document.createElement("div");
    card.className = "radar-card";
    const limits = state.payload.indicators.map(ind => ind.limit ?? null);
    const complete = limits.every(v => Number.isFinite(v));
    const exceeded = complete && r.values.some((v,i) => v > limits[i]);
    const canvasId = `radar-canvas-${idx}`;
    card.innerHTML = `<div class="radar-time">${r.t_label}</div>
      <div class="radar-status ${exceeded ? 'warn' : 'ok'}">${complete ? (exceeded ? 'Есть превышения пределов' : 'Все показатели в допустимой зоне') : 'Задайте индивидуальные пределы K₁–K₁₅'}</div>
      <canvas id="${canvasId}" width="900" height="650"></canvas>
      <div class="radar-legend"><span style="color:#1d4ed8">● Вычисленные значения</span>　<span style="color:#dc2626">● Предельные значения</span></div>`;
    grid.appendChild(card);
    drawRadarChart(canvasId, limits, r.values);
  });
}

function drawRadarChart(canvasId, initialVals, currentVals, threshold) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const W = canvas.width;
  const H = canvas.height;
  ctx.clearRect(0, 0, W, H);

  const cx = W / 2;
  const cy = H / 2 + 6;
  const maxR = 255;
  const n = currentVals.length;

  const levels = [0.2, 0.4, 0.6, 0.8, 1.0];
  levels.forEach((lvl, li) => {
    ctx.strokeStyle = li === levels.length - 1 ? "#94a3b8" : "#cbd5e1";
    ctx.lineWidth = li === levels.length - 1 ? 1.1 : 0.8;
    ctx.beginPath();
    ctx.arc(cx, cy, maxR * lvl, 0, Math.PI * 2);
    ctx.stroke();
  });

  // Лучи и внешние подписи показателей K1..K15 с увеличенным радиальным отступом
  ctx.fillStyle = "#334155";
  for (let i = 0; i < n; i++) {
    const angle = -Math.PI / 2 + (2 * Math.PI * i) / n;
    const x2 = cx + maxR * Math.cos(angle);
    const y2 = cy + maxR * Math.sin(angle);

    ctx.strokeStyle = "#e2e8f0";
    ctx.lineWidth = 0.8;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(x2, y2);
    ctx.stroke();

    const lx = cx + (maxR + 20) * Math.cos(angle);
    const ly = cy + (maxR + 20) * Math.sin(angle);
    drawIndexedLabel(ctx, "", "K", String(i + 1), lx, ly, 14, true);
  }

  // Подписи значений по вертикальному радиусу круга (0.25, 0.50, 0.75, 1.00),
  // размещаем чуть правее оси, чтобы не пересекались с верхней подписью K1
  ctx.font = "9px sans-serif";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  levels.forEach((lvl) => {
    const yPos = cy - maxR * lvl;
    const label = lvl.toFixed(2);
    const tw = ctx.measureText(label).width;
    ctx.fillStyle = "rgba(250, 251, 252, 0.92)";
    ctx.fillRect(cx + 4, yPos - 5, tw + 4, 10);
    ctx.fillStyle = "#475569";
    ctx.fillText(label, cx + 6, yPos);
  });

  ctx.save();
  ctx.beginPath();
  ctx.arc(cx, cy, maxR, 0, Math.PI * 2);
  ctx.clip();

  // Индивидуальные пределы. Контур появляется после заполнения всех значений.
  if (initialVals.every(v => Number.isFinite(v))) {
    ctx.strokeStyle = "#dc2626";
    ctx.lineWidth = 2;
    ctx.beginPath();
    initialVals.forEach((v,i) => {
      const angle = -Math.PI/2 + 2*Math.PI*i/n;
      const x = cx + maxR*v*Math.cos(angle), y = cy + maxR*v*Math.sin(angle);
      if (i === 0) ctx.moveTo(x,y); else ctx.lineTo(x,y);
    });
    ctx.closePath(); ctx.stroke();
    initialVals.forEach((v,i) => {
      const angle = -Math.PI/2 + 2*Math.PI*i/n;
      ctx.beginPath(); ctx.fillStyle = "#dc2626";
      ctx.arc(cx+maxR*v*Math.cos(angle),cy+maxR*v*Math.sin(angle),4,0,2*Math.PI); ctx.fill();
    });
  }

  // Синий полигон (текущие значения t)
  ctx.fillStyle = "rgba(59, 130, 246, 0.24)";
  ctx.strokeStyle = "#1d4ed8";
  ctx.lineWidth = 1.6;
  ctx.beginPath();
  currentVals.forEach((v, i) => {
    const clamped = Math.max(0, Math.min(1, v));
    const angle = -Math.PI / 2 + (2 * Math.PI * i) / n;
    const r = maxR * clamped;
    const x = cx + r * Math.cos(angle);
    const y = cy + r * Math.sin(angle);
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.closePath();
  ctx.stroke();
  currentVals.forEach((v,i) => {
    const angle = -Math.PI/2 + 2*Math.PI*i/n;
    ctx.beginPath(); ctx.fillStyle = "#1d4ed8";
    ctx.arc(cx+maxR*v*Math.cos(angle),cy+maxR*v*Math.sin(angle),4,0,2*Math.PI); ctx.fill();
  });

  ctx.restore();
}

function renderEquations(explanations) {
  const list = document.getElementById("equations-list");
  list.innerHTML = "";

  explanations.forEach((item) => {
    const card = document.createElement("div");
    card.className = "eq-card";

    const fLines = item.step2_functions
      .map((l) => `<div class="eq-step-line">${l}</div>`)
      .join("");
    const rLines = item.step3_perturbations
      .map((l) => `<div class="eq-step-line">${l}</div>`)
      .join("");

    card.innerHTML = `
      <div class="eq-card-top">
        <div>
          <div class="eq-title">dK<sub>${item.eq_idx}</sub>/dt — K<sub>${item.eq_idx}</sub></div>
          <div class="eq-subtitle">${item.name}</div>
        </div>
        <div class="eq-deriv-box">
          <div class="eq-deriv-label">Производная при t = 0</div>
          <div class="eq-deriv-val">${item.derivative_t0.toFixed(5)}</div>
        </div>
      </div>

      <div class="eq-step">
        <div class="eq-step-title">1. Исходное уравнение</div>
        <div class="eq-step-line">${item.step1_formula}</div>
      </div>

      <div class="eq-step">
        <div class="eq-step-title">2. Числовая подстановка в функции</div>
        ${fLines || '<div class="eq-step-line">Вспомогательные функции f<sub>i</sub> в данном уравнении не используются.</div>'}
      </div>

      <div class="eq-step">
        <div class="eq-step-title">3. Влияние внешних возмущений</div>
        ${rLines}
      </div>

      <div class="eq-step">
        <div class="eq-step-title">4. Полная подстановка</div>
        <div class="eq-step-line">${item.step4_expression}</div>
        <div class="eq-step-line result">${item.step4_result}</div>
      </div>
    `;
    list.appendChild(card);
  });
}
