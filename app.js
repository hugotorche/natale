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
  traditional: "#3dbe78",
  modern: "#e15b6a",
  regional: "#e0c36a",
  foreign: "#8eb7d6",
  invented: "#c7b0e4",
  unclassified: "#7d756c",
};

const BADGE = {
  A: "A · Official registry",
  B: "B · Regional or press",
  C: "C · Collected proxy",
};

const LOCAL = ["traditional", "modern", "regional"];

const state = {
  index: null,
  europe: null,
  country: null,
  iso: "FR",
  highlight: null,
  yearIndex: null,
  sex: "all",
  rank: "local",
};

const $ = (id) => document.getElementById(id);

function escapeHash(iso) {
  return "#/" + iso;
}

function readHash() {
  const match = location.hash.match(/^#\/([A-Za-z0-9-]{2,12})$/);
  return match ? match[1].toUpperCase() : null;
}

function readQuery() {
  const value = new URL(location.href).searchParams.get("country");
  if (value && /^[A-Za-z0-9-]{2,12}$/.test(value)) return value.toUpperCase();
  return null;
}

function activeSeries() {
  const extra = (state.country && state.country.by_sex) || {};
  if (state.sex === "girls" && extra.girls && extra.girls.length) return extra.girls;
  if (state.sex === "boys" && extra.boys && extra.boys.length) return extra.boys;
  return state.country.series;
}

function formatPeriod(period) {
  const quarter = /^(\d{4})-Q([1-4])$/.exec(period);
  return quarter ? quarter[1] + " Q" + quarter[2] : period;
}

function periodOrdinal(period) {
  const quarter = /^(\d{4})-Q([1-4])$/.exec(period);
  if (quarter) return Number(quarter[1]) * 4 + Number(quarter[2]);
  const year = /^(\d{4})$/.exec(period);
  return year ? Number(year[1]) : null;
}

function kickerFor(sex) {
  if (sex === "girls") return "Share of published girls";
  if (sex === "boys") return "Share of published boys";
  return "Share of published births";
}

function whoFor(sex) {
  if (sex === "girls") return "girls";
  if (sex === "boys") return "boys";
  return "births";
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

function formatShare(births, share) {
  if (births > 0 && Number(share) < 0.1) return "<0.1%";
  return formatPct(share);
}

function formatLeader(item) {
  return formatShare(item.births, item.share);
}

function formatShift(value) {
  const number = Number(value);
  const sign = number > 0 ? "+" : "";
  return sign + number.toFixed(1);
}

function localShare(row) {
  const sum = LOCAL.reduce((total, key) => total + Number(row[key] || 0), 0);
  return Math.round(sum * 10) / 10;
}

function registerForShape(shapeId) {
  if (!state.index) return null;
  if (state.index.countries.some((country) => country.iso2 === shapeId)) return shapeId;
  if (shapeId === "GB" && state.index.countries.some((country) => country.iso2 === "EW")) return "EW";
  return null;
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
    const grain = country.granularity === "quarter" ? "Quarter" : "Year";
    meta.textContent = country.confidence + " · " + country.from + "–" + country.to + " · " + grain;
    link.append(name, meta);
    host.append(link);
  }
  $("empty").hidden = shown !== 0;
  $("sample").textContent = state.index.grain_rule || "";
}

function renderRank() {
  const host = $("sorts");
  host.replaceChildren();
  for (const [value, label] of [["local", "Local"], ["shift", "Shift"], ["traditional", "Traditional"]]) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label;
    button.setAttribute("aria-pressed", state.rank === value ? "true" : "false");
    button.addEventListener("click", () => {
      state.rank = value;
      renderRank();
    });
    host.append(button);
  }
  const rows = state.index.countries.slice();
  if (state.rank === "shift") rows.sort((a, b) => a.shift - b.shift || a.name.localeCompare(b.name));
  else if (state.rank === "traditional") rows.sort((a, b) => b.traditional - a.traditional || a.name.localeCompare(b.name));
  else rows.sort((a, b) => b.continuity - a.continuity || a.name.localeCompare(b.name));
  const table = document.createElement("table");
  table.className = "rank-table";
  const head = document.createElement("tr");
  for (const [text, quiet] of [["Register", false], ["Local", false], ["Shift", false], ["Traditional", true], ["Foreign", true], ["Unclassified", true]]) {
    const th = document.createElement("th");
    th.textContent = text;
    if (quiet) th.className = "quiet";
    head.append(th);
  }
  const thead = document.createElement("thead");
  thead.append(head);
  const body = document.createElement("tbody");
  for (const country of rows) {
    const tr = document.createElement("tr");
    if (country.iso2 === state.iso) tr.setAttribute("aria-current", "true");
    const name = document.createElement("td");
    const link = document.createElement("a");
    link.href = escapeHash(country.iso2);
    link.textContent = country.name;
    name.append(link);
    tr.append(name);
    const cells = [
      [formatPct(country.continuity), "local"],
      [formatShift(country.shift), ""],
      [formatPct(country.traditional), "quiet"],
      [formatPct(country.foreign), "quiet"],
      [formatPct(country.unclassified), "quiet"],
    ];
    for (const [text, className] of cells) {
      const td = document.createElement("td");
      td.textContent = text;
      if (className) td.className = className;
      tr.append(td);
    }
    body.append(tr);
  }
  table.append(thead, body);
  $("rank").replaceChildren(table);
  $("rank-note").textContent =
    (state.index.continuity_rule || "") +
    " A low local stock is often the unclassified tail, not the foreign list. Read those two columns beside the score.";
}

function renderMap() {
  const svg = $("map");
  const note = $("map-note");
  if (!state.europe) {
    note.textContent = "The map did not load. The list below still opens a register.";
    return;
  }
  const ns = "http://www.w3.org/2000/svg";
  svg.setAttribute("viewBox", state.europe.viewBox);
  svg.replaceChildren();
  for (const shape of state.europe.shapes) {
    const iso = registerForShape(shape.id);
    const path = document.createElementNS(ns, "path");
    path.setAttribute("d", shape.d);
    const title = document.createElementNS(ns, "title");
    const known = iso && state.index.countries.find((country) => country.iso2 === iso);
    title.textContent = known ? known.name : shape.name;
    path.append(title);
    if (!iso) path.setAttribute("class", "off");
    else {
      path.setAttribute("class", iso === state.iso ? "on" : "live");
      path.addEventListener("click", () => {
        location.hash = escapeHash(iso);
      });
    }
    svg.append(path);
  }
  note.textContent = state.europe.note || "";
}

function setBadge(country) {
  const badge = $("badge");
  badge.textContent = BADGE[country.confidence] || country.confidence;
  badge.className = "pill " + country.confidence.toLowerCase();
  const grain = country.granularity === "quarter" ? "Quarter" : "Year";
  $("grain").textContent = grain;
  let note = country.grain_note || "";
  if (country.gaps && country.gaps.length) {
    note += " Missing, and not estimated: " + country.gaps.join(", ") + ".";
  }
  $("grain-note").textContent = note;
  $("vintage").textContent = country.vintage_note || "";
}

function chartSegments(series) {
  const keys = series.map((row) => periodOrdinal(row.period));
  const segments = [];
  let start = 0;
  for (let i = 1; i <= series.length; i += 1) {
    const broken = i === series.length || keys[i] == null || keys[i - 1] == null || keys[i] !== keys[i - 1] + 1;
    if (broken) {
      segments.push([start, i]);
      start = i;
    }
  }
  return segments;
}

function yearTicks(count) {
  return [0, Math.floor((count - 1) / 2), count - 1];
}

function quarterTicks(series) {
  const indexes = [];
  for (let i = 0; i < series.length; i += 1) {
    if (i === 0 || series[i].period.slice(0, 4) !== series[i - 1].period.slice(0, 4)) indexes.push(i);
  }
  if (indexes.length <= 5) return indexes;
  const step = Math.ceil((indexes.length - 1) / 4);
  const picked = [];
  for (let i = 0; i < indexes.length; i += step) picked.push(indexes[i]);
  const last = indexes[indexes.length - 1];
  if (picked[picked.length - 1] !== last) picked.push(last);
  return picked;
}

function drawChart() {
  const series = activeSeries();
  const svg = $("chart");
  const width = 720;
  const height = 360;
  const pad = { l: 44, r: 16, t: 16, b: 36 };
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

  svg.append(el("rect", { x: "0", y: "0", width: String(width), height: String(height), fill: "transparent" }));

  for (const mark of [0, 25, 50, 75, 100]) {
    const y = yAt(mark);
    svg.append(el("line", {
      x1: pad.l, x2: width - pad.r, y1: y, y2: y,
      stroke: "#d4af5a", "stroke-opacity": mark === 0 ? "0.7" : "0.18", "stroke-width": "1",
    }));
    const label = el("text", {
      x: pad.l - 8, y: y + 4, "text-anchor": "end",
      "font-size": "12", "font-family": "ui-monospace, monospace", fill: "#a89b88",
    });
    label.textContent = String(mark);
    svg.append(label);
  }

  const segments = chartSegments(series);
  for (let ki = 0; ki < ORDER.length; ki += 1) {
    const key = ORDER[ki];
    const group = el("g", { "data-cat": key });
    if (state.highlight && state.highlight !== key) group.setAttribute("opacity", "0.16");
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

  const quarterly = series.some((row) => row.period.indexOf("-Q") !== -1);
  const ticks = quarterly ? quarterTicks(series) : yearTicks(n);
  const seen = new Set();
  for (const index of ticks) {
    if (seen.has(index)) continue;
    seen.add(index);
    const label = el("text", {
      x: xAt(index), y: height - 10,
      "text-anchor": index === 0 ? "start" : index === n - 1 ? "end" : "middle",
      "font-size": "13", "font-family": "ui-monospace, monospace", fill: "#c8bfae",
    });
    label.textContent = quarterly ? series[index].period.slice(0, 4) : series[index].period;
    svg.append(label);
  }

  const active = state.yearIndex == null ? n - 1 : state.yearIndex;
  svg.append(el("line", {
    id: "cursor",
    x1: xAt(active), x2: xAt(active), y1: pad.t, y2: pad.t + innerH,
    stroke: "#d4af5a", "stroke-width": "1.25",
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
  const row = activeSeries()[index];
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
  title.textContent = formatPeriod(row.period);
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
  births.textContent = formatInt(row.births) + " published " + whoFor(state.sex);
  host.append(births);
  renderScore();
  renderOrigins(row);
}

function renderTip(index, event) {
  const row = activeSeries()[index];
  const tip = $("tip");
  const lines = [formatPeriod(row.period)];
  for (const key of ORDER) lines.push(LABELS[key] + "  " + formatPct(row[key]));
  lines.push(formatInt(row.births) + " published");
  tip.textContent = lines.join("\n");
  tip.style.whiteSpace = "pre";
  tip.hidden = false;
  const pad = 16;
  const box = tip.getBoundingClientRect();
  let x = event.clientX + pad;
  let y = event.clientY + pad;
  if (x + box.width > window.innerWidth - 8) x = event.clientX - box.width - pad;
  if (y + box.height > window.innerHeight - 8) y = event.clientY - box.height - pad;
  tip.style.left = Math.max(8, x) + "px";
  tip.style.top = Math.max(8, y) + "px";
}

function renderScore() {
  const series = activeSeries();
  const opening = localShare(series[0]);
  const latest = localShare(series[series.length - 1]);
  const shift = Math.round((latest - opening) * 10) / 10;
  const host = $("score");
  host.replaceChildren();
  const title = document.createElement("h2");
  title.textContent = "Continuity";
  const num = document.createElement("p");
  num.className = "score-num";
  num.textContent = formatPct(latest);
  const meta = document.createElement("p");
  meta.className = "score-meta";
  meta.textContent =
    "Local stock in " + formatPeriod(series[series.length - 1].period) +
    ", " + whoFor(state.sex) + ". Opened at " + formatPct(opening) +
    " in " + formatPeriod(series[0].period) + ". Shift " + formatShift(shift) + ".";
  const note = document.createElement("p");
  note.className = "origin-note";
  note.textContent = "Traditional, modern local, and regional. Not ancestry, and not a verdict.";
  host.append(title, num, meta, note);
}

function renderOrigins(row) {
  const host = $("origins");
  host.replaceChildren();
  const title = document.createElement("h2");
  title.textContent = "Foreign by origin";
  host.append(title);
  const origins = (row.origins || []).filter((item) => item.births > 0);
  if (!origins.length) {
    const empty = document.createElement("p");
    empty.className = "origin-note";
    empty.textContent = "No published name on the foreign list in this period.";
    host.append(empty);
  } else {
    const max = Math.max(...origins.map((item) => item.births));
    for (const item of origins) {
      const line = document.createElement("div");
      line.className = "origin-row";
      const swatch = document.createElement("i");
      swatch.className = "swatch foreign";
      const name = document.createElement("span");
      name.textContent = item.origin;
      const pct = document.createElement("span");
      pct.className = "pct";
      pct.textContent = formatShare(item.births, item.share);
      const bar = document.createElement("span");
      bar.className = "bar";
      const fill = document.createElement("i");
      fill.style.width = Math.max(4, Math.round(item.births / max * 100)) + "%";
      bar.append(fill);
      const who = document.createElement("p");
      who.className = "origin-who";
      const leaders = item.leaders || [];
      who.textContent = leaders.length
        ? leaders.map((leader) => leader.name + " " + formatLeader(leader)).join(" · ")
        : "";
      line.append(swatch, name, pct, bar, who);
      host.append(line);
    }
  }
  const note = document.createElement("p");
  note.className = "origin-note";
  note.textContent = state.country.origin_note || state.index.origin_rule || "";
  host.append(note);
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
      renderReadout(state.yearIndex == null ? activeSeries().length - 1 : state.yearIndex);
    });
    host.append(button);
  }
}

function renderTable() {
  const table = document.createElement("table");
  const head = document.createElement("tr");
  const yearTh = document.createElement("th");
  yearTh.textContent = "Period";
  head.append(yearTh);
  for (const key of ORDER) {
    const th = document.createElement("th");
    th.textContent = LABELS[key];
    head.append(th);
  }
  const thead = document.createElement("thead");
  thead.append(head);
  const body = document.createElement("tbody");
  for (const row of activeSeries()) {
    const tr = document.createElement("tr");
    const year = document.createElement("td");
    year.textContent = formatPeriod(row.period);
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

function renderStory() {
  const series = activeSeries();
  const first = series[0];
  const last = series[series.length - 1];
  const who = whoFor(state.sex);
  $("story").textContent =
    "From " + formatPeriod(first.period) + " to " + formatPeriod(last.period) +
    ", the local stock went from " + formatPct(localShare(first)) +
    " to " + formatPct(localShare(last)) + " of published " + who +
    ". Traditional local names went from " + formatPct(first.traditional) +
    " to " + formatPct(last.traditional) + ".";
}

function renderSex() {
  const host = $("sexes");
  const extra = state.country.by_sex || {};
  const available = extra.girls && extra.girls.length && extra.boys && extra.boys.length;
  host.replaceChildren();
  host.hidden = !available;
  if (!available) {
    state.sex = "all";
    return;
  }
  for (const [value, label] of [["all", "All"], ["girls", "Girls"], ["boys", "Boys"]]) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label;
    button.setAttribute("aria-pressed", state.sex === value ? "true" : "false");
    button.addEventListener("click", () => {
      if (state.sex === value) return;
      const current = activeSeries()[state.yearIndex == null ? 0 : state.yearIndex];
      state.sex = value;
      const next = activeSeries();
      const kept = next.findIndex((row) => row.period === current.period);
      state.yearIndex = kept >= 0 ? kept : next.length - 1;
      $("chart-kicker").textContent = kickerFor(state.sex);
      $("tip").hidden = true;
      drawChart();
      renderSex();
      renderLegend();
      renderReadout(state.yearIndex);
      renderStory();
      renderTable();
    });
    host.append(button);
  }
}

function renderCountry() {
  const country = state.country;
  document.title = country.name + " · Natale";
  $("view").hidden = false;
  $("status").textContent = "";
  $("cname").textContent = country.name;
  setBadge(country);
  state.highlight = null;
  state.sex = "all";
  state.yearIndex = country.series.length - 1;
  $("tip").hidden = true;
  $("chart-kicker").textContent = kickerFor("all");
  renderSex();
  drawChart();
  renderLegend();
  renderReadout(state.yearIndex);
  renderStory();
  renderTable();
  renderSources(country);
  renderSelector();
  renderMap();
  renderRank();
}

async function show(iso) {
  const known = state.index.countries.some((country) => country.iso2 === iso);
  renderMap();
  renderRank();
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
    const index = yearFromEvent(event);
    renderReadout(index);
    renderTip(index, event);
  };
  svg.addEventListener("pointermove", move);
  svg.addEventListener("pointerdown", move);
  svg.addEventListener("pointerleave", () => {
    $("tip").hidden = true;
  });
  svg.addEventListener("keydown", (event) => {
    if (!state.country) return;
    const last = activeSeries().length - 1;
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
  try {
    state.europe = await loadJson("data/europe.json");
  } catch (error) {
    state.europe = null;
  }
  const requested = readHash() || readQuery();
  await show(requested || state.index.featured);
  window.addEventListener("hashchange", () => {
    const next = readHash();
    if (next) show(next);
    else show(state.index.featured);
  });
}

main();
