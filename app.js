// Aggregate counts from the December 2026 run. No lead-level data here.
const FUNNEL = [
  { label: "Deduped leads", value: 4666 },
  { label: "Structure gate: pass", value: 1697 },
  { label: "Manually reviewed (top 50)", value: 50 },
];

const GATE = [
  { label: "Pass", value: 1697, cls: "pass" },
  { label: "Unknown (manual look)", value: 1516, cls: "unknown" },
  { label: "Fail (kept in pool)", value: 1453, cls: "fail" },
];

// Synthetic example leads for the scoring playground. Not real companies.
const EXAMPLES = [
  { name: "Example A — regional-language dubbing tool", category: "Tools / infra",
    team: true, evidence: true, novelty: [5, 5, 4], traction: 1 },
  { name: "Example B — well-known consumer app", category: "Consumer",
    team: true, evidence: true, novelty: [1, 0, 3], traction: 5 },
  { name: "Example C — indie game studio, small community", category: "Games / IP",
    team: true, evidence: true, novelty: [4, 5, 5], traction: 2 },
  { name: "Example D — anonymous repo, no team found", category: "Tools / infra",
    team: false, evidence: false, novelty: [5, 5, 5], traction: 0 },
  { name: "Example E — creator platform, growing fast", category: "Platforms",
    team: true, evidence: true, novelty: [3, 2, 4], traction: 4 },
  { name: "Example F — named founder, product not live yet", category: "Consumer",
    team: true, evidence: false, novelty: [4, 4, 3], traction: 0 },
  { name: "Example G — niche hardware prototype", category: "Frontier",
    team: true, evidence: true, novelty: [5, 4, 2], traction: 1 },
  { name: "Example H — copycat of a global product", category: "Platforms",
    team: true, evidence: true, novelty: [0, 1, 3], traction: 3 },
];

function barRow(label, value, max, cls) {
  const pct = Math.max(0.5, (value / max) * 100);
  return `<div class="bar-row">
    <div class="bar-label">${label}</div>
    <div class="bar-track"><div class="bar-fill ${cls || ""}" style="width:${pct}%"></div></div>
    <div class="bar-value">${value.toLocaleString("en-IN")}</div>
  </div>`;
}

document.getElementById("funnel").innerHTML =
  FUNNEL.map((s) => barRow(s.label, s.value, FUNNEL[0].value)).join("");
document.getElementById("gate").innerHTML =
  GATE.map((s) => barRow(s.label, s.value, 4666, s.cls)).join("");

function structure(lead) {
  if (lead.team && lead.evidence) return "pass";
  if (lead.team || lead.evidence) return "unknown";
  return "fail";
}

const categorySelect = document.getElementById("filter-category");
[...new Set(EXAMPLES.map((l) => l.category))].forEach((c) => {
  const opt = document.createElement("option");
  opt.value = c;
  opt.textContent = c;
  categorySelect.appendChild(opt);
});

function render() {
  const wN = parseFloat(document.getElementById("w-novelty").value);
  const wT = parseFloat(document.getElementById("w-traction").value);
  document.getElementById("w-novelty-val").textContent = wN.toFixed(1);
  document.getElementById("w-traction-val").textContent = wT.toFixed(1);
  const category = categorySelect.value;

  const rows = EXAMPLES
    .filter((l) => !category || l.category === category)
    .map((l) => {
      const novelty = l.novelty.reduce((a, b) => a + b, 0);
      const weighted = wN * (novelty / 3) + wT * l.traction;
      return { ...l, novelty, weighted, gate: structure(l) };
    })
    .sort((a, b) => b.weighted - a.weighted);

  document.getElementById("rows").innerHTML = rows.map((l) => `<tr>
    <td>${l.name}</td><td>${l.category}</td><td>${l.gate}</td>
    <td class="num">${l.novelty}</td><td class="num">${l.traction}</td>
    <td class="num">${l.weighted.toFixed(2)}</td></tr>`).join("");
}

["w-novelty", "w-traction", "filter-category"].forEach((id) =>
  document.getElementById(id).addEventListener("input", render));
render();
