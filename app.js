// Dashboard logic. data.json comes from LLM output over podcast transcripts: treat every string as untrusted,
// insert it only as text (never innerHTML) and allow only https links.
"use strict";

const POINTS = { eingetroffen: 1, teilweise: 0.5, falsch: 0 };
const SYMBOL = { eingetroffen: "●", teilweise: "◐", falsch: "×", offen: "○" };
// shortcut: verbal confidence -> probability is our assumption, to be agreed with the user before publishing Brier scores
const PROB = { sicher: 0.9, wahrscheinlich: 0.7, vielleicht: 0.4 };
const PEOPLE = [["Pip", "pip"], ["Glöckler", "gl"]];

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  for (const c of children) if (c != null) node.append(c);
  return node;
}
const safeUrl = (u) => (typeof u === "string" && u.startsWith("https://") ? u : null);
const judged = (rows) => rows.filter((r) => r.status in POINTS);
const points = (rows) => judged(rows).reduce((s, r) => s + POINTS[r.status], 0);
const pct = (rows) => (judged(rows).length ? Math.round((100 * points(rows)) / judged(rows).length) + " %" : "–");
const fmt = (n) => n.toLocaleString("de-DE", { maximumFractionDigits: 1 });

function renderScore(data) {
  const [p, g] = PEOPLE.map(([name]) => data.filter((r) => r.speaker === name));
  document.getElementById("s-pip").textContent = fmt(points(p));
  document.getElementById("s-gl").textContent = fmt(points(g));
  document.querySelector(".board").classList.toggle("tie", points(p) === points(g));
  const open = data.filter((r) => r.status === "offen").length;
  document.getElementById("score-context").textContent =
    `Trefferquote Pip ${pct(p)}, Glöckler ${pct(g)}. ${judged(data).length} Prognosen bewertet, ${open} noch offen.`;
}

function renderLanes(data, years) {
  const per = (name, y) => points(data.filter((r) => r.speaker === name && r.year === y));
  const max = Math.max(1, ...PEOPLE.flatMap(([n]) => years.map((y) => per(n, y))));
  const box = document.getElementById("lanes");
  box.replaceChildren(el("div", { class: "lane years", "aria-hidden": "true" }, el("span"),
    el("div", { class: "track" }, ...years.map((y) => el("div", { class: "seg" }, String(y))))));
  for (const [name, cls] of PEOPLE) {
    const segs = years.map((y) => {
      const v = per(name, y);
      return el("div", { class: "seg" },
        el("div", { class: "bar", style: `width:${(100 * v) / max}%` }),
        el("small", {}, `${fmt(v)} Pkt.`));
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

function renderExpert(data) {
  const by = (key) => [...new Set(data.map((r) => r[key]))].sort();
  const cell = (rows) => `${pct(rows)} (${judged(rows).length})`;
  const split = (filter) => PEOPLE.map(([n]) => cell(data.filter((r) => r.speaker === n && filter(r))));
  document.getElementById("expert-body").replaceChildren(
    table("Trefferquote nach Thema (bewertete Prognosen)", ["Thema", "Pip", "Glöckler"],
      by("topic").map((t) => [t, ...split((r) => r.topic === t)])),
    table("Kalibrierung: Wer „sicher“ sagt, sollte öfter richtig liegen", ["Wie sicher klang es?", "Pip", "Glöckler"],
      ["sicher", "wahrscheinlich", "vielleicht"].map((h) => [h, ...split((r) => r.hedging === h)])),
    table("Brier-Score (0 = perfekt, kleiner ist besser)", ["", "Pip", "Glöckler"],
      [["Brier-Score", ...PEOPLE.map(([n]) => brier(data.filter((r) => r.speaker === n)))]]),
    el("p", { class: "note" }, "Für den Brier-Score übersetzen wir „sicher“ in 90 %, „wahrscheinlich“ in 70 % und „vielleicht“ in 40 %. Das ist eine Annahme."),
  );
}

function renderList(data) {
  const f = Object.fromEntries(new FormData(document.getElementById("filters")));
  const rows = data.filter((r) => (!f.year || String(r.year) === f.year) && (!f.speaker || r.speaker === f.speaker)
    && (!f.topic || r.topic === f.topic) && (!f.status || r.status === f.status));
  document.getElementById("count").textContent = `${rows.length} von ${data.length} Prognosen`;
  document.getElementById("predictions").replaceChildren(...rows.map((r) => {
    const cls = r.speaker === "Pip" ? "pip" : "gl";
    const audio = safeUrl(r.audio), source = safeUrl(r.source);
    const meta = el("p", { class: "meta" }, `${r.topic}, für ${r.year}, klang ${r.hedging}. `,
      audio ? el("a", { href: audio }, "Anhören") : null,
      source ? " · " : null, source ? el("a", { href: source, rel: "nofollow noopener" }, "Quelle") : null);
    return el("li", { class: "pred" },
      el("div", {}, el("div", { class: "status" }, `${SYMBOL[r.status] || "○"} ${r.status}`),
        el("div", { class: "who" }, el("span", { class: `dot ${cls}`, "aria-hidden": "true" }), r.speaker)),
      el("div", {}, el("p", { class: "claim" }, r.claim), r.quote ? el("blockquote", {}, `„${r.quote}“`) : null,
        r.reason ? el("p", { class: "meta" }, r.reason) : null, meta));
  }));
}

function fillSelect(name, values) {
  document.querySelector(`select[name=${name}]`).append(...values.map((v) => el("option", {}, String(v))));
}

async function main() {
  let data = [];
  try {
    data = (await (await fetch("data.json")).json()).filter((r) => r.speaker === "Pip" || r.speaker === "Glöckler");
  } catch {
    document.getElementById("count").textContent = "Daten konnten nicht geladen werden.";
    return;
  }
  const years = [...new Set(data.map((r) => r.year).filter(Number.isInteger))].sort();
  fillSelect("year", years);
  fillSelect("topic", [...new Set(data.map((r) => r.topic))].sort());
  renderScore(data);
  renderLanes(data, years);
  renderExpert(data);
  renderList(data);
  document.getElementById("filters").addEventListener("change", () => renderList(data));
  for (const b of document.querySelectorAll(".mode button")) {
    b.addEventListener("click", () => {
      for (const o of document.querySelectorAll(".mode button")) o.setAttribute("aria-pressed", String(o === b));
      document.getElementById("expert").hidden = b.dataset.mode !== "expert";
    });
  }
}
main();
