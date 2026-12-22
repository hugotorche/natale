const LABELS = {
  traditional: "Traditional local",
  modern: "Modern local",
  regional: "Regional",
  foreign: "Global / foreign",
  invented: "Invented",
  unclassified: "Unclassified",
};

const ORDER = [
  "traditional",
  "modern",
  "regional",
  "foreign",
  "invented",
  "unclassified",
];

const COLORS = {
  traditional: "#14452f",
  modern: "#a62639",
  regional: "#b8860b",
  foreign: "#1f4e79",
  invented: "#6b4c9a",
  unclassified: "#8a8175",
};

const BADGE = {
  A: "A · Official registry",
  B: "B · Regional or press",
  C: "C · Collected proxy",
};

const state = {
  index: null,
  country: null,
  iso: "FR",
  highlight: null,
  yearIndex: null,
};

const $ = (id) => document.getElementById(id);

function escapeHash(iso) {
  return "#/" + iso;
}

function readHash() {
  const match = location.hash.match(/^#\/([A-Za-z0-9-]{2,12})$/);
  return match ? match[1].toUpperCase() : null;
}

function countryUrl(iso) {
  const url = new URL(location.href);
  url.hash = escapeHash(iso);
  url.search = "";
  return url.toString();
}

function formatInt(value) {
  return Number(value).toLocaleString("en-GB");
}

function formatPct(value) {
  return Number(value).toFixed(1) + "%";
}

function formatLeader(item) {
  if (item.births > 0 && Number(item.share) < 0.1) return "<0.1%";
  return Number(item.share).toFixed(1) + "%";
}

async function loadJson(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(path + " " + response.status);
  return response.json();
}

function renderSelector() {
  const query = $("filter").value.trim().toLowerCase();
  const host = $("countries");
  host.replaceChildren();
  let shown = 0;
  for (const country of state.index.countries) {
    if (query && !country.name.toLowerCase().includes(query)) continue;
    shown += 1;
    const link = document.createElement("a");
    link.className = "country";
    link.href = escapeHash(country.iso2);
    if (country.iso2 === state.iso) link.setAttribute("aria-current", "true");
    const name = document.createElement("span");
    name.className = "country-name";
    name.textContent = country.name;
    const meta = document.createElement("span");
    meta.className = "country-meta";
    meta.textContent = country.confidence + " · " + country.from + "–" + country.to + " · " + country.granularity;
    link.append(name, meta);
    host.append(link);
  }
  $("empty").hidden = shown !== 0;
  const names = state.index.countries.map((country) => country.name).join(", ");
  $("sample").textContent = "In this cut: " + names + ". Official annual counts only. A missing year stays blank.";
}

function setBadge(country) {
  const badge = $("badge");
  badge.textContent = BADGE[country.confidence] || country.confidence;
  badge.className = "pill " + country.confidence.toLowerCase();
  const grain = country.granularity === "year" ? "Year" : "Quarter";
  $("grain").textContent = grain;
  $("grain-note").textContent = country.grain_note;
}

function chartSegments(series) {
  const years = series.map((row) => Number(row.period.slice(0, 4)));
  const segments = [];
  let start = 0;
  for (let i = 1; i <= series.length; i += 1) {
    if (i === series.length || years[i] !== years[i - 1] + 1) {
      segments.push([start, i]);
      start = i;
    }
  }
  return segments;
}

function drawChart() {
  const series = state.country.series;
  const svg = $("chart");
  const width = 720;
  const height = 360;
  const pad = { l: 56, r: 20, t: 14, b: 46 };
  const innerW = width - pad.l - pad.r;
  const innerH = height - pad.t - pad.b;
  const n = series.length;
  const xAt = (i) => pad.l + (n === 1 ? innerW / 2 : (i / (n - 1)) * innerW);
  const yAt = (share) => pad.t + (1 - share / 100) * innerH;
  const ns = "http://www.w3.org/2000/svg";
  svg.setAttribute("viewBox", "0 0 " + width + " " + height);
  svg.replaceChildren();

  function el(name, attrs) {
    const node = document.createElementNS(ns, name);
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    return node;
  }

  for (const mark of [0, 25, 50, 75, 100]) {
    const y = yAt(mark);
    svg.append(el("line", {
      x1: pad.l, x2: width - pad.r, y1: y, y2: y,
      stroke: "#111827", "stroke-opacity": mark === 0 ? "1" : "0.15", "stroke-width": mark === 0 ? "2" : "1",
    }));
    const label = el("text", {
      x: pad.l - 8, y: y + 5, "text-anchor": "end", "font-size": "18", "font-weight": "700", fill: "#111827",
    });
    label.textContent = String(mark);
    svg.append(label);
  }

  const segments = chartSegments(series);
  for (let ki = 0; ki < ORDER.length; ki += 1) {
    const key = ORDER[ki];
    const group = el("g", { "data-cat": key });
    if (state.highlight && state.highlight !== key) group.setAttribute("opacity", "0.18");
    for (const [a, b] of segments) {
      if (b - a === 1) {
        const i = a;
        let below = 0;
        for (let k = 0; k < ki; k += 1) below += Number(series[i][ORDER[k]] || 0);
        const value = Number(series[i][key] || 0);
        const y = yAt(below + value);
        group.append(el("rect", {
          x: (xAt(i) - 4).toFixed(1),
          y: y.toFixed(1),
          width: "8",
          height: Math.max(0, yAt(below) - y).toFixed(1),
          fill: COLORS[key],
        }));
        continue;
      }
      if (b - a < 2) continue;
      const top = [];
      const bottom = [];
      for (let i = a; i < b; i += 1) {
        let below = 0;
        for (let k = 0; k < ki; k += 1) below += Number(series[i][ORDER[k]] || 0);
        const value = Number(series[i][key] || 0);
        top.push([xAt(i), yAt(below + value)]);
        bottom.push([xAt(i), yAt(below)]);
      }
      const forward = top.map((point, index) => (index === 0 ? "M" : "L") + point[0].toFixed(1) + " " + point[1].toFixed(1)).join(" ");
      const back = bottom.reverse().map((point) => "L" + point[0].toFixed(1) + " " + point[1].toFixed(1)).join(" ");
      group.append(el("path", { d: forward + " " + back + " Z", fill: COLORS[key] }));
    }
    svg.append(group);
  }

  const ticks = [0, Math.floor((n - 1) / 2), n - 1];
  const seen = new Set();
  for (const index of ticks) {
    if (seen.has(index)) continue;
    seen.add(index);
    const label = el("text", {
      x: xAt(index), y: height - 12, "text-anchor": index === 0 ? "start" : index === n - 1 ? "end" : "middle",
      "font-size": "22", "font-weight": "700", fill: "#111827",
    });
    label.textContent = series[index].period;
    svg.append(label);
  }

  const active = state.yearIndex == null ? n - 1 : state.yearIndex;
  svg.append(el("line", {
    id: "cursor",
    x1: xAt(active), x2: xAt(active), y1: pad.t, y2: pad.t + innerH,
    stroke: "#111827", "stroke-width": "2",
  }));

  svg.dataset.padLeft = String(pad.l);
  svg.dataset.innerW = String(innerW);
  svg.dataset.count = String(n);
}

function yearFromEvent(event) {
  const svg = $("chart");
  const point = svg.createSVGPoint();
  point.x = event.clientX;
  point.y = event.clientY;
  const local = point.matrixTransform(svg.getScreenCTM().inverse());
  const padLeft = Number(svg.dataset.padLeft);
  const innerW = Number(svg.dataset.innerW);
  const count = Number(svg.dataset.count);
  if (count <= 1) return 0;
  const ratio = (local.x - padLeft) / innerW;
  return Math.max(0, Math.min(count - 1, Math.round(ratio * (count - 1))));
}

function renderReadout(index) {
  const row = state.country.series[index];
  state.yearIndex = index;
  const cursor = $("chart").querySelector("#cursor");
  if (cursor && $("chart").dataset.count) {
    const count = Number($("chart").dataset.count);
    const padLeft = Number($("chart").dataset.padLeft);
    const innerW = Number($("chart").dataset.innerW);
    const x = padLeft + (count === 1 ? innerW / 2 : (index / (count - 1)) * innerW);
    cursor.setAttribute("x1", x);
    cursor.setAttribute("x2", x);
  }
  const host = $("readout");
  host.replaceChildren();
  const title = document.createElement("h2");
  title.textContent = row.period;
  host.append(title);
  for (const key of ORDER) {
    const line = document.createElement("div");
    line.className = "row";
    if (state.highlight && state.highlight !== key) line.style.opacity = "0.35";
    const swatch = document.createElement("i");
    swatch.className = "swatch " + key;
    const name = document.createElement("span");
    name.className = "name";
    name.textContent = LABELS[key];
    const pct = document.createElement("span");
    pct.className = "pct";
    pct.textContent = formatPct(row[key]);
    line.append(swatch, name, pct);
    const who = document.createElement("p");
    who.className = "who";
    const leaders = (row.leaders && row.leaders[key]) || [];
    who.textContent = leaders.length
      ? leaders.map((item) => item.name + " " + formatLeader(item)).join(" · ")
      : "No name in this band.";
    line.append(who);
    host.append(line);
  }
  const births = document.createElement("p");
  births.className = "births";
  births.textContent = formatInt(row.births) + " published births";
  host.append(births);
}

function renderLegend() {
  const host = $("legend");
  host.replaceChildren();
  for (const key of ORDER) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "swatch-btn";
    button.setAttribute("aria-pressed", state.highlight === key ? "true" : "false");
    const swatch = document.createElement("i");
    swatch.className = "swatch " + key;
    button.append(swatch, document.createTextNode(LABELS[key]));
    button.addEventListener("click", () => {
      state.highlight = state.highlight === key ? null : key;
      drawChart();
      renderLegend();
      renderReadout(state.yearIndex == null ? state.country.series.length - 1 : state.yearIndex);
    });
    host.append(button);
  }
}

function renderTable() {
  const table = document.createElement("table");
  const head = document.createElement("tr");
  const yearTh = document.createElement("th");
  yearTh.textContent = "Year";
  head.append(yearTh);
  for (const key of ORDER) {
    const th = document.createElement("th");
    th.textContent = LABELS[key];
    head.append(th);
  }
  const thead = document.createElement("thead");
  thead.append(head);
  const body = document.createElement("tbody");
  for (const row of state.country.series) {
    const tr = document.createElement("tr");
    const year = document.createElement("td");
    year.textContent = row.period;
    tr.append(year);
    for (const key of ORDER) {
      const td = document.createElement("td");
      td.textContent = formatPct(row[key]);
      tr.append(td);
    }
    body.append(tr);
  }
  table.append(thead, body);
  $("table").replaceChildren(table);
}

function renderSources(country) {
  const list = $("sources");
  list.replaceChildren();
  for (const source of country.sources) {
    const item = document.createElement("li");
    const link = document.createElement("a");
    link.href = source.url;
    link.textContent = source.label;
    link.rel = "noreferrer";
    link.target = "_blank";
    item.append(link);
    list.append(item);
  }
  const method = $("method");
  method.className = "method";
  method.replaceChildren();
  for (const paragraph of country.methodology) {
    const p = document.createElement("p");
    p.textContent = paragraph;
    method.append(p);
  }
  const denom = document.createElement("p");
  denom.textContent = country.denominator;
  method.append(denom);
  const note = document.createElement("p");
  note.textContent = country.confidence_note;
  method.append(note);
}

function renderCountry() {
  const country = state.country;
  document.title = country.name + " · Natale";
  $("view").hidden = false;
  $("status").textContent = "";
  $("cname").textContent = country.name;
  setBadge(country);
  state.highlight = null;
  state.yearIndex = country.series.length - 1;
  drawChart();
  renderLegend();
  renderReadout(state.yearIndex);
  renderTable();
  renderSources(country);
  renderSelector();
}

async function show(iso) {
  const known = state.index.countries.some((country) => country.iso2 === iso);
  if (!known) {
    state.iso = null;
    $("view").hidden = true;
    document.title = "Natale";
    $("status").textContent = iso + " is not in this sample.";
    renderSelector();
    return;
  }
  state.iso = iso;
  $("status").textContent = "Loading " + iso + "…";
  try {
    state.country = await loadJson("data/countries/" + iso.toLowerCase() + ".json");
  } catch (error) {
    $("view").hidden = true;
    $("status").textContent = "The figures did not load.";
    return;
  }
  renderCountry();
}

function bindChart() {
  const svg = $("chart");
  svg.tabIndex = 0;
  const move = (event) => {
    if (!state.country) return;
    renderReadout(yearFromEvent(event));
  };
  svg.addEventListener("pointermove", move);
  svg.addEventListener("pointerdown", move);
  svg.addEventListener("keydown", (event) => {
    if (!state.country) return;
    const last = state.country.series.length - 1;
    const current = state.yearIndex == null ? last : state.yearIndex;
    if (event.key === "ArrowRight") {
      event.preventDefault();
      renderReadout(Math.min(last, current + 1));
    } else if (event.key === "ArrowLeft") {
      event.preventDefault();
      renderReadout(Math.max(0, current - 1));
    }
  });
}

async function copyLink() {
  const iso = state.iso || state.index.featured;
  const url = countryUrl(iso);
  const button = $("copy");
  try {
    await navigator.clipboard.writeText(url);
  } catch (error) {
    const area = document.createElement("textarea");
    area.value = url;
    document.body.append(area);
    area.select();
    document.execCommand("copy");
    area.remove();
  }
  button.textContent = "Copied";
  setTimeout(() => { button.textContent = "Copy link"; }, 1600);
}

async function main() {
  bindChart();
  $("filter").addEventListener("input", renderSelector);
  $("copy").addEventListener("click", copyLink);
  try {
    state.index = await loadJson("data/index.json");
  } catch (error) {
    $("status").textContent = "The country list did not load.";
    return;
  }
  const requested = readHash();
  await show(requested || state.index.featured);
  window.addEventListener("hashchange", () => {
    const next = readHash();
    if (next) show(next);
    else show(state.index.featured);
  });
}

main();
