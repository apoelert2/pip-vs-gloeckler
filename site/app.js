// Dashboard logic. data.json comes from LLM output over podcast transcripts: treat every string as untrusted,
// insert it only as text (never innerHTML) and allow only https links.
"use strict";

const POINTS = { eingetroffen: 1, teilweise: 0.5, falsch: 0 };
const SYMBOL = { eingetroffen: "●", teilweise: "◐", falsch: "×", offen: "○" };
// verbal confidence -> probability: our assumption, agreed 2026-12-22 and stated on the page (docs/adr/0006)
const PROB = { sicher: 0.9, wahrscheinlich: 0.7, vielleicht: 0.4 };
const PEOPLE = [["Pip", "pip"], ["Glöckler", "gl"]];
const NOW = new Date().getFullYear();
// year axes stop at the current year: predictions for later years can't be resolved yet (list filter "später")
const pastYears = (data) => [...new Set(data.map((r) => r.year).filter((y) => Number.isInteger(y) && y <= NOW))].sort();

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  for (const c of children) if (c != null) node.append(c);
  return node;
}
const safeUrl = (u) => (typeof u === "string" && u.startsWith("https://") ? u : null);
const judged = (rows) => rows.filter((r) => r.status in POINTS);
const points = (rows) => judged(rows).reduce((s, r) => s + POINTS[r.status], 0);
// main score is the hit rate: Pip makes ~3x as many predictions, so summed points would mostly measure talkativeness
const rate = (rows) => (judged(rows).length ? points(rows) / judged(rows).length : null);
const pct = (rows) => (rate(rows) === null ? "–" : Math.round(100 * rate(rows)) + " %");
const near = (rows) => rows.filter((r) => r.near_miss).length;
const fmt = (n) => n.toLocaleString("de-DE", { maximumFractionDigits: 1 });

function renderScore(data) {
  const [p, g] = PEOPLE.map(([name]) => data.filter((r) => r.speaker === name));
  document.getElementById("s-pip").textContent = pct(p);
  document.getElementById("s-gl").textContent = pct(g);
  document.querySelector(".board").classList.toggle("tie", pct(p) === pct(g));
  const open = data.filter((r) => r.status === "offen").length;
  document.getElementById("score-context").textContent =
    `Trefferquote: Anteil der eingetroffenen Prognosen (teilweise = halber Punkt). Bewertet: Pip ${judged(p).length}, Glöckler ${judged(g).length}; ${open} noch offen, davon ${data.filter((r) => r.year > NOW).length} für die Jahre nach ${NOW}. Knapp daneben (mind. 80 % des Zahlenziels, zählt als falsch): Pip ${near(p)}, Glöckler ${near(g)}. Punkte: Pip ${fmt(points(p))}, Glöckler ${fmt(points(g))}.`;
}

function renderLanes(data, years) {
  const per = (name, y) => data.filter((r) => r.speaker === name && r.year === y);
  const box = document.getElementById("lanes");
  box.replaceChildren(el("div", { class: "lane years", "aria-hidden": "true" }, el("span"),
    el("div", { class: "track" }, ...years.map((y) => el("div", { class: "seg" }, String(y))))));
  for (const [name, cls] of PEOPLE) {
    const segs = years.map((y) => {
      const rows = per(name, y);
      return el("div", { class: "seg" },
        el("div", { class: "bar", style: `width:${100 * (rate(rows) || 0)}%` }),
        el("small", {}, `${pct(rows)} (n=${judged(rows).length})`));
    });
    box.append(el("div", { class: `lane ${cls}` }, el("span", { class: "lane-name" }, name), el("div", { class: "track" }, ...segs)));
  }
}

function table(caption, head, rows) {
  return el("table", {}, el("caption", {}, caption),
    el("thead", {}, el("tr", {}, ...head.map((h, i) => el("th", i ? { class: "num" } : {}, h)))),
    el("tbody", {}, ...rows.map((r) => el("tr", {}, ...r.map((c, i) => el("td", i ? { class: "num" } : {}, c))))));
}

function brier(rows) {
  const scored = judged(rows).filter((r) => r.hedging in PROB);
  if (!scored.length) return "–";
  return (scored.reduce((s, r) => s + (PROB[r.hedging] - POINTS[r.status]) ** 2, 0) / scored.length).toFixed(3);
}

const SVG = "http://www.w3.org/2000/svg";
function svg(tag, attrs = {}, ...children) {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  for (const c of children) if (c != null) node.append(c);
  return node;
}

// Heatmap topic x year per person: one hue light->dark, same 0-100 % scale for both (small multiples).
function heatmap(data, name, cls, years, topics) {
  const grid = el("div", { class: "heat", style: `grid-template-columns: 8rem repeat(${years.length}, 1fr)` },
    el("span"), ...years.map((y) => el("span", { class: "heat-head" }, String(y))));
  for (const t of topics) {
    grid.append(el("span", { class: "heat-row" }, t));
    for (const y of years) {
      const rows = data.filter((r) => r.speaker === name && r.topic === t && r.year === y);
      const r = rate(rows), n = judged(rows).length;
      const label = r === null ? `${name}, ${t}, ${y}: keine bewertete Prognose` : `${name}, ${t}, ${y}: ${Math.round(r * 100)} % von ${n}`;
      const cell = el(r === null ? "span" : "button", {
        // text color switch points computed for best contrast (docs/design/CONCEPT.md, dark mode)
        class: `heat-cell ${cls}${r === null ? " empty" : ""}${r >= 0.59 ? " strong" : ""}${r >= 0.88 ? " max" : ""}`,
        style: r === null ? "" : `--a:${(0.12 + 0.88 * r).toFixed(2)}`, title: label,
        "aria-label": r === null ? label : `${label}. In der Liste zeigen`,
      }, r === null ? "" : `${Math.round(r * 100)} %`, r === null ? null : el("small", {}, `n=${n}`));
      if (r !== null) {
        cell.type = "button";
        cell.addEventListener("click", () => showInList({ speaker: name, year: String(y), topic: t, status: "" }));
      }
      grid.append(cell);
    }
  }
  return el("figure", { class: "heat-fig" }, el("figcaption", {}, el("span", { class: `dot ${cls}`, "aria-hidden": "true" }), ` ${name}`), grid);
}

// Heatmap click: set the list filters, let the form's change handler re-render, open and scroll to the list.
function showInList(values) {
  const form = document.getElementById("filters");
  for (const [k, v] of Object.entries(values)) form.elements[k].value = v;
  form.dispatchEvent(new Event("change"));
  const list = document.getElementById("all");
  list.open = true;
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  list.scrollIntoView({ behavior: still ? "auto" : "smooth", block: "start" });
  list.querySelector("summary").focus({ preventScroll: true });
}

// Reliability diagram: stated confidence (x) vs. actual hit rate (y); the diagonal is perfect calibration.
function calibration(data) {
  const W = 340, H = 320, M = 56, R = 28, x = (v) => M + v * (W - M - R), y = (v) => H - M - v * (H - M - 14);
  const plot = svg("svg", { viewBox: `0 0 ${W} ${H}`, class: "calib", role: "img",
    "aria-label": "Kalibrierung: angekündigte Sicherheit gegen tatsächliche Trefferquote" });
  for (const v of [0, 0.5, 1]) {
    plot.append(svg("line", { x1: x(0), x2: x(1), y1: y(v), y2: y(v), class: "grid" }),
      svg("text", { x: M - 6, y: y(v) + 4, "text-anchor": "end" }, `${v * 100} %`),
      svg("text", { x: x(v), y: H - M + 18, "text-anchor": "middle" }, `${v * 100} %`));
  }
  plot.append(svg("line", { x1: x(0), y1: y(0), x2: x(1), y2: y(1), class: "diag" }),
    svg("text", { x: x(0.98), y: y(0.98) + 16, "text-anchor": "end", class: "diag-label" }, "perfekt kalibriert"),
    svg("text", { x: x(0.5), y: H - 4, "text-anchor": "middle" }, "So sicher klang es"),
    svg("text", { x: 12, y: y(0.5), "text-anchor": "middle", transform: `rotate(-90 12 ${y(0.5)})` }, "So oft stimmte es"));
  // direct labels sit left of each series' first point, away from lines and the diagonal
  for (const [name, cls] of PEOPLE) {
    const pts = Object.entries(PROB).map(([h, p]) => {
      const rows = data.filter((r) => r.speaker === name && r.hedging === h);
      return { h, p, r: rate(rows), n: judged(rows).length };
    }).filter((d) => d.r !== null).sort((a, b) => a.p - b.p);
    if (!pts.length) continue;
    plot.append(svg("polyline", { points: pts.map((d) => `${x(d.p)},${y(d.r)}`).join(" "), class: `series ${cls}` }));
    for (const d of pts) {
      plot.append(svg("circle", { cx: x(d.p), cy: y(d.r), r: Math.min(10, 4 + Math.sqrt(d.n)), class: `pt ${cls}` },
        svg("title", {}, `${name}, „${d.h}“ (${d.p * 100} %): stimmte zu ${Math.round(d.r * 100)} %, n=${d.n}`)));
    }
    const first = pts[0];
    plot.append(svg("text", { x: x(first.p) - 14, y: y(first.r) + (cls === "pip" ? -6 : 14), "text-anchor": "end", class: "series-label" }, name));
  }
  return el("figure", { class: "calib-fig" }, el("figcaption", {}, "Kalibrierung: Wer „sicher“ sagt, sollte öfter richtig liegen"), plot);
}

function renderExpert(data) {
  const by = (key) => [...new Set(data.map((r) => r[key]))].sort();
  const cell = (rows) => `${pct(rows)} (${judged(rows).length})`;
  const split = (filter) => PEOPLE.map(([n]) => cell(data.filter((r) => r.speaker === n && filter(r))));
  const years = pastYears(data);
  const topics = by("topic");
  document.getElementById("expert-body").replaceChildren(
    el("div", { class: "charts" },
      el("div", { class: "heats" }, el("h3", {}, "Trefferquote nach Thema und Jahr"),
        ...PEOPLE.map(([n, c]) => heatmap(data, n, c, years, topics)),
        el("p", { class: "note" }, "Kräftigere Farbe = öfter richtig. n = Zahl der bewerteten Prognosen; bei kleinem n ist die Quote wackelig. Leere Felder: nichts bewertet.")),
      calibration(data)),
    el("h3", {}, "Die Zahlen als Tabelle"),
    table("Trefferquote nach Thema (bewertete Prognosen)", ["Thema", "Pip", "Glöckler"],
      by("topic").map((t) => [t, ...split((r) => r.topic === t)])),
    table("Kalibrierung: Wer „sicher“ sagt, sollte öfter richtig liegen", ["Wie sicher klang es?", "Pip", "Glöckler"],
      ["sicher", "wahrscheinlich", "vielleicht"].map((h) => [h, ...split((r) => r.hedging === h)])),
    table("Brier-Score (0 = perfekt, kleiner ist besser)", ["", "Pip", "Glöckler"],
      [["Brier-Score", ...PEOPLE.map(([n]) => brier(data.filter((r) => r.speaker === n)))]]),
    el("p", { class: "note" }, "Für den Brier-Score übersetzen wir „sicher“ in 90 %, „wahrscheinlich“ in 70 % und „vielleicht“ in 40 %. Das ist eine Annahme."),
  );
}

// numeric target: "Ziel 25.000 Abonnenten, erreicht 22.000 (88 %)"; the percentage is computed here, not by the LLM
function goal(r) {
  if (typeof r.target !== "number" || typeof r.actual !== "number" || !r.target) return null;
  const unit = r.unit ? ` ${r.unit}` : "";
  return el("p", { class: "meta" }, `Ziel ${fmt(r.target)}${unit}, erreicht ${fmt(r.actual)} (${Math.round((100 * r.actual) / r.target)} %).`);
}

function renderList(data) {
  const f = Object.fromEntries(new FormData(document.getElementById("filters")));
  const rows = data.filter((r) => (!f.year || (f.year === "später" ? r.year > NOW : String(r.year) === f.year)) && (!f.speaker || r.speaker === f.speaker)
    && (!f.topic || r.topic === f.topic) && (!f.status || r.status === f.status));
  document.getElementById("count").textContent = `${rows.length} von ${data.length} Prognosen`;
  document.getElementById("predictions").replaceChildren(...rows.map((r) => {
    const cls = r.speaker === "Pip" ? "pip" : "gl";
    const audio = safeUrl(r.audio), source = safeUrl(r.source);
    const meta = el("p", { class: "meta" }, `${r.topic}, für ${r.year}, klang ${r.hedging}. `,
      audio ? el("a", { href: audio }, `${r.number ? "Folge #" + r.number : "Bonusfolge"}${r.time ? (r.time_checked === false ? " ab ca. " : " ab ") + r.time : ""} anhören`) : null,
      source ? " · " : null, source ? el("a", { href: source, rel: "nofollow noopener" }, "Quelle") : null);
    return el("li", { class: "pred" },
      el("div", {}, el("div", { class: "status" }, `${SYMBOL[r.status] || "○"} ${r.status}${r.near_miss ? ", knapp" : ""}`),
        el("div", { class: "who" }, el("span", { class: `dot ${cls}`, "aria-hidden": "true" }), r.speaker)),
      el("div", {}, el("p", { class: "claim" }, r.claim), r.quote ? el("blockquote", {}, `„${r.quote}“`) : null,
        r.reason ? el("p", { class: "meta" }, r.reason) : null, goal(r), meta));
  }));
}

function fillSelect(name, values) {
  document.querySelector(`select[name=${name}]`).append(...values.map((v) => el("option", {}, String(v))));
}

// Footer: how much time and compute this project took (tools/effort.py --site).
async function renderEffort() {
  let e;
  try { e = await (await fetch("effort.json")).json(); } catch { return; }
  const mio = (n) => (n >= 1e6 ? (n / 1e6).toLocaleString("de-DE", { maximumFractionDigits: 1 }) + " Mio." : n.toLocaleString("de-DE"));
  const usd = (v) => (typeof v !== "number" ? "Preis noch nicht geprüft"
    : v < 0.01 ? "unter 1 Cent" : `ca. ${v.toLocaleString("de-DE", { maximumFractionDigits: v < 10 ? 2 : 0 })} $`);
  const h = Math.floor(e.active_minutes / 60), m = e.active_minutes % 60;
  const stats = [
    ["Aktive Arbeit", `${h} h ${m} min`],
    ["Claude", `${mio(e.claude.tokens_in + e.claude.tokens_out)} Tokens, ${usd(e.claude.cost_usd)}`],
    ["DeepSeek", `${mio(e.deepseek.tokens_in + e.deepseek.tokens_out)} Tokens, ${usd(e.deepseek.cost_usd)}`],
    ["Stand", new Date(e.updated).toLocaleDateString("de-DE")],
  ];
  document.getElementById("effort").replaceChildren(...stats.map(([k, v]) => el("div", {}, el("dt", {}, k), el("dd", {}, v))));
}

// Theme switch: the <head> script already applied saved choice or system setting; this keeps the switch in sync.
function initTheme() {
  const btn = document.getElementById("theme");
  const sync = () => btn.setAttribute("aria-checked", String(document.documentElement.dataset.theme === "dark"));
  sync();
  btn.addEventListener("click", () => {
    const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem("theme", next); } catch { /* private mode: choice lasts for this page view */ }
    sync();
  });
}

async function main() {
  initTheme();
  renderEffort();
  let data = [];
  try {
    data = (await (await fetch("data.json")).json()).filter((r) => r.speaker === "Pip" || r.speaker === "Glöckler");
  } catch {
    document.getElementById("count").textContent = "Daten konnten nicht geladen werden.";
    return;
  }
  const years = pastYears(data);
  fillSelect("year", [...years, "später"]);
  fillSelect("topic", [...new Set(data.map((r) => r.topic))].sort());
  renderScore(data);
  renderLanes(data, years);
  renderExpert(data);
  renderList(data);
  document.getElementById("list-n").textContent = `(${data.length})`;
  document.getElementById("filters").addEventListener("change", () => renderList(data));
  for (const b of document.querySelectorAll(".mode button")) {
    b.addEventListener("click", () => {
      for (const o of document.querySelectorAll(".mode button")) o.setAttribute("aria-pressed", String(o === b));
      document.getElementById("expert").hidden = b.dataset.mode !== "expert";
      document.getElementById("all").open = b.dataset.mode === "expert";  // simple mode: list collapsed by default
    });
  }
}
main();
