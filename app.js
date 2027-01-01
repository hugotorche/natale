const LABELS = {
  traditional: "Traditional local",
  modern: "Modern local",
  regional: "Regional",
  foreign: "Foreign",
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

const ORIGIN_COLORS = {
  Arabic: "#e0a15a",
  Italian: "#7eb0d4",
  Hebrew: "#c9a6e0",
  English: "#8fbfa8",
  Irish: "#5eae8a",
  International: "#e4d39a",
  Latin: "#b7c4d4",
  Portuguese: "#e09a78",
  "Greek or Arabic": "#d2b48c",
};

const BADGE = {
  A: "A · Complete annual register",
  B: "B · Not the complete register",
  C: "C · Collected outside the office file",
};

const LOCAL = ["traditional", "modern", "regional"];

const NAME_LINE = "#d4af5a";
const NAME_LINE_B = "#e15b6a";

const state = {
  index: null,
  europe: null,
  southAmerica: null,
  asia: null,
  africa: null,
  northAmerica: null,
  continent: "europe",
  country: null,
  iso: "FR",
  highlight: null,
  yearIndex: null,
  sex: "all",
  script: "kanji",
  readings: null,
  readingsIso: null,
  rank: "local",
  view: "chart",
  yearFrom: null,
  yearTo: null,
  roster: null,
  rosterIso: null,
  tracks: null,
  tracksIso: null,
  nameStock: "local",
  nameBand: "common",
  namePick: null,
  nameCompare: null,
  nameYear: null,
  nameScope: "one",
  acrossIsos: [],
  acrossRosters: {},
  acrossReadings: {},
  acrossPick: null,
  favourites: [],
  pendingOpen: null,
};

const FAV_KEY = "natale.favourites";
let favStore = "memory";

const $ = (id) => document.getElementById(id);

let jumpToCountry = false;

function stackedLayout() {
  return window.matchMedia("(max-width: 979px)").matches;
}

function scrollBehavior() {
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth";
}

function markCountryPick() {
  jumpToCountry = true;
}

function countryPane() {
  if (state.view === "names") return $("names-view");
  if (state.view === "chart") return $("view");
  return null;
}

function maybeJumpToCountry() {
  if (!jumpToCountry) return;
  jumpToCountry = false;
  if (!stackedLayout()) return;
  const pane = countryPane();
  if (!pane || pane.hidden) return;
  requestAnimationFrame(() => {
    pane.scrollIntoView({ behavior: scrollBehavior(), block: "start" });
  });
}

function goToTop() {
  window.scrollTo({ top: 0, left: 0, behavior: scrollBehavior() });
}

function syncTopArrow() {
  const button = $("to-top");
  if (!button) return;
  const show = stackedLayout() && window.scrollY > 80;
  button.hidden = !show;
}

function selectRegister(iso) {
  markCountryPick();
  const next = escapeHash(iso);
  if (location.hash === next) {
    maybeJumpToCountry();
    return;
  }
  location.hash = next;
}

function routeHash(iso, view) {
  if (view === "sources") return "#/" + iso + "/sources";
  if (view === "names") return "#/" + iso + "/names";
  return "#/" + iso;
}

function escapeHash(iso) {
  return routeHash(iso, state.view);
}

function readHash() {
  const match = location.hash.match(/^#\/([A-Za-z0-9-]{2,12})(?:\/(sources|names))?$/i);
  if (!match) return null;
  return { iso: match[1].toUpperCase(), view: match[2] ? match[2].toLowerCase() : "chart" };
}

function readQuery() {
  const value = new URL(location.href).searchParams.get("country");
  if (value && /^[A-Za-z0-9-]{2,12}$/.test(value)) return value.toUpperCase();
  return null;
}

function sexSeries() {
  const extra = (state.country && state.country.by_sex) || {};
  if (state.sex === "girls" && extra.girls && extra.girls.length) return extra.girls;
  if (state.sex === "boys" && extra.boys && extra.boys.length) return extra.boys;
  return state.country ? state.country.series : [];
}

function yearOf(period) {
  const year = /^(\d{4})/.exec(String(period));
  return year ? Number(year[1]) : null;
}

function inStudy(period) {
  const year = yearOf(period);
  if (year == null || state.yearFrom == null || state.yearTo == null) return true;
  return year >= state.yearFrom && year <= state.yearTo;
}

function activeSeries() {
  return sexSeries().filter((row) => inStudy(row.period));
}

function studyExtent() {
  let min = null;
  let max = null;
  for (const country of (state.index && state.index.countries) || []) {
    const from = Number(country.from);
    const to = Number(country.to);
    if (Number.isFinite(from)) min = min == null ? from : Math.min(min, from);
    if (Number.isFinite(to)) max = max == null ? to : Math.max(max, to);
  }
  return { min, max };
}

function studyPoints(country) {
  return (country.points || []).filter((point) => {
    if (state.yearFrom != null && point.y < state.yearFrom) return false;
    if (state.yearTo != null && point.y > state.yearTo) return false;
    return true;
  });
}

function renderYears() {
  const host = $("years");
  if (!host || !state.index) return;
  const extent = studyExtent();
  if (extent.min == null || extent.max == null) return;
  if (state.yearFrom == null) state.yearFrom = extent.min;
  if (state.yearTo == null) state.yearTo = extent.max;
  host.replaceChildren();
  const label = document.createElement("span");
  label.className = "order-by";
  label.textContent = "Years";
  const fromRead = document.createElement("span");
  fromRead.className = "year-read";
  const toRead = document.createElement("span");
  toRead.className = "year-read";
  const track = document.createElement("div");
  track.className = "year-range";
  const from = document.createElement("input");
  const to = document.createElement("input");
  for (const input of [from, to]) {
    input.type = "range";
    input.min = String(extent.min);
    input.max = String(extent.max);
    input.step = "1";
  }
  from.setAttribute("aria-label", "First year");
  to.setAttribute("aria-label", "Last year");
  const paint = () => {
    const span = Math.max(1, extent.max - extent.min);
    track.style.setProperty("--a", ((state.yearFrom - extent.min) / span) * 100 + "%");
    track.style.setProperty("--b", ((state.yearTo - extent.min) / span) * 100 + "%");
    fromRead.textContent = String(state.yearFrom);
    toRead.textContent = String(state.yearTo);
    from.value = String(state.yearFrom);
    to.value = String(state.yearTo);
    from.style.zIndex = state.yearFrom >= state.yearTo - 1 ? "4" : "3";
    to.style.zIndex = state.yearFrom >= state.yearTo - 1 ? "3" : "4";
  };
  const apply = (active) => {
    let start = Number(from.value);
    let end = Number(to.value);
    if (start > end) {
      if (active === from) end = start;
      else start = end;
    }
    const previous = activeSeries()[state.yearIndex];
    state.yearFrom = start;
    state.yearTo = end;
    paint();
    const series = activeSeries();
    let index = series.length - 1;
    if (previous) {
      const kept = series.findIndex((row) => row.period === previous.period);
      if (kept >= 0) index = kept;
    }
    state.yearIndex = series.length ? index : null;
    $("tip").hidden = true;
    if (state.country) {
      drawChart();
      renderLegend();
      renderReadout(state.yearIndex == null ? 0 : state.yearIndex);
      renderTable();
    }
    renderRank();
  };
  from.addEventListener("input", () => apply(from));
  to.addEventListener("input", () => apply(to));
  from.addEventListener("pointerdown", () => { from.style.zIndex = "5"; });
  to.addEventListener("pointerdown", () => { to.style.zIndex = "5"; });
  track.addEventListener("pointerdown", (event) => {
    if (event.target !== track) return;
    const rect = track.getBoundingClientRect();
    const ratio = rect.width ? (event.clientX - rect.left) / rect.width : 0;
    const year = Math.round(extent.min + Math.min(1, Math.max(0, ratio)) * (extent.max - extent.min));
    const active = Math.abs(year - state.yearFrom) <= Math.abs(year - state.yearTo) ? from : to;
    active.value = String(year);
    apply(active);
  });
  track.append(from, to);
  host.append(label, fromRead, track, toRead);
  paint();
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

function whoFor(sex, country) {
  if (sex === "girls") return "girls";
  if (sex === "boys") return "boys";
  if (country && country.unit) return country.unit;
  return "births";
}

function peopleWord(country) {
  if (state.sex === "girls") return "girls";
  if (state.sex === "boys") return "boys";
  if (country && country.unit) return country.unit;
  return "children";
}

function publishedLine(country, row, sex) {
  if (country && country.figures === "weights") {
    return "Published " + (country.coverage || "list");
  }
  if (sex) return formatInt(row.births) + " published " + whoFor(sex, country);
  if (country && country.unit) return formatInt(row.births) + " published " + country.unit;
  return formatInt(row.births) + " published";
}

function safeSourceUrl(url) {
  try {
    const parsed = new URL(url);
    return parsed.protocol === "https:" ? parsed.href : "";
  } catch {
    return "";
  }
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

function formatLineShare(value) {
  const number = Number(value);
  if (number > 0 && number < 0.1) return "<0.1%";
  return formatPct(number);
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

function chartLines(series) {
  const lines = [];
  function add(id, label, color, values, kind) {
    lines.push({ id, label, color, values, kind });
  }
  for (const key of ["traditional", "modern", "regional", "invented"]) {
    const values = series.map((row) => Number(row[key] || 0));
    if (values.some((value) => value > 0)) add(key, LABELS[key], COLORS[key], values, "band");
  }
  const names = [];
  const seen = new Set();
  for (const row of series) {
    for (const item of row.origins || []) {
      if (!seen.has(item.origin)) {
        seen.add(item.origin);
        names.push(item.origin);
      }
    }
  }
  const originValues = {};
  for (const name of names) {
    originValues[name] = series.map((row) => {
      const item = (row.origins || []).find((origin) => origin.origin === name);
      return item ? Number(item.share) : 0;
    });
  }
  const shown = names.filter((name) => Math.max(...originValues[name]) >= 0.2);
  const hidden = names.filter((name) => !shown.includes(name));
  shown.sort((a, b) => originValues[b][originValues[b].length - 1] - originValues[a][originValues[a].length - 1]);
  shown.forEach((name) => {
    add("origin:" + name, name, originColor(name), originValues[name], "origin");
  });
  if (hidden.length) {
    const values = series.map((_, index) => {
      const sum = hidden.reduce((total, name) => total + originValues[name][index], 0);
      return Math.round(sum * 10) / 10;
    });
    if (values.some((value) => value >= 0.1)) {
      add("origin:other", "Other foreign", "#9aa7b2", values, "origin");
    }
  }
  const tail = series.map((row) => Number(row.unclassified || 0));
  if (tail.some((value) => value > 0)) {
    add("unclassified", LABELS.unclassified, COLORS.unclassified, tail, "tail");
  }
  return lines;
}

function originColor(name) {
  if (ORIGIN_COLORS[name]) return ORIGIN_COLORS[name];
  const palette = ["#d7a15a", "#7eb0d4", "#c9a6e0", "#8fbfa8", "#e09a78", "#b7c4d4", "#e4d39a", "#d98b9a", "#9bb7a0", "#c4b48a"];
  let hash = 0;
  for (const ch of name) hash = (hash * 33 + ch.charCodeAt(0)) >>> 0;
  return palette[hash % palette.length];
}

function linesAt(series, index) {
  return chartLines(series)
    .map((line) => ({ line, value: Number(line.values[index]) || 0 }))
    .sort((a, b) => b.value - a.value || a.line.label.localeCompare(b.line.label));
}

function lineLeaders(row, line) {
  if (line.kind === "band" || line.id === "unclassified") {
    const key = line.id === "unclassified" ? "unclassified" : line.id;
    return (row.leaders && row.leaders[key]) || [];
  }
  if (!line.id.startsWith("origin:") || line.id === "origin:other") return [];
  const name = line.id.slice("origin:".length);
  const item = (row.origins || []).find((origin) => origin.origin === name);
  return (item && item.leaders) || [];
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

function revealCurrentRank() {
  const scroller = $("rank");
  const row = scroller.querySelector("tr[aria-current='true']");
  if (!row) return;
  const head = scroller.querySelector("thead");
  const headH = head ? head.getBoundingClientRect().height : 0;
  const box = scroller.getBoundingClientRect();
  const rowBox = row.getBoundingClientRect();
  const topLimit = box.top + headH;
  if (rowBox.top < topLimit) scroller.scrollTop -= topLimit - rowBox.top;
  else if (rowBox.bottom > box.bottom) scroller.scrollTop += rowBox.bottom - box.bottom;
}

function renderRank(reveal) {
  const scroller = $("rank");
  const kept = scroller.scrollTop;
  const host = $("sorts");
  host.replaceChildren();
  const order = document.createElement("span");
  order.className = "order-by";
  order.textContent = "Order by";
  host.append(order);
  for (const [value, label] of [["local", "Local"], ["shift", "Shift"], ["traditional", "Traditional"], ["foreign", "Foreign"]]) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label;
    button.setAttribute("aria-pressed", state.rank === value ? "true" : "false");
    button.addEventListener("click", () => {
      state.rank = value;
      renderRank(true);
    });
    host.append(button);
  }
  const rows = [];
  for (const country of state.index.countries) {
    if (continentOf(country) !== state.continent) continue;
    const points = studyPoints(country);
    if (!points.length) continue;
    const first = points[0];
    const last = points[points.length - 1];
    rows.push({
      ...country,
      continuity: last.c,
      shift: Math.round((last.c - first.c) * 10) / 10,
      traditional: last.t,
      foreign: last.f,
    });
  }
  if (!rows.length) {
    const empty = document.createElement("p");
    empty.className = "rank-note";
    const onContinent = state.index.countries.some((country) => continentOf(country) === state.continent);
    empty.textContent = onContinent
      ? "No register publishes a year in this range."
      : "No register here has a counted name pool across several years. Europe needs at least a top 50, and also lists a top 30 when it covers more than five years. South America and Asia also list a top 20 when it covers more than five years. North America lists a counted national file. Africa appears once five registers are listed.";
    $("rank").replaceChildren(empty);
    return;
  }
  if (state.rank === "shift") rows.sort((a, b) => a.shift - b.shift || a.name.localeCompare(b.name));
  else if (state.rank === "traditional") rows.sort((a, b) => b.traditional - a.traditional || a.name.localeCompare(b.name));
  else if (state.rank === "foreign") rows.sort((a, b) => b.foreign - a.foreign || a.name.localeCompare(b.name));
  else rows.sort((a, b) => b.continuity - a.continuity || a.name.localeCompare(b.name));
  const table = document.createElement("table");
  table.className = "rank-table";
  const head = document.createElement("tr");
  for (const [text, quiet] of [["#", false], ["Country", false], ["Grade", false], ["Local", false], ["Shift", false], ["Traditional", true], ["Foreign", true]]) {
    const th = document.createElement("th");
    th.textContent = text;
    if (text === "#") th.className = "place";
    else if (text === "Grade") th.className = "grade";
    else if (quiet) th.className = "quiet";
    head.append(th);
  }
  const thead = document.createElement("thead");
  thead.append(head);
  const body = document.createElement("tbody");
  rows.forEach((country, index) => {
    const tr = document.createElement("tr");
    if (country.iso2 === state.iso) tr.setAttribute("aria-current", "true");
    const place = document.createElement("td");
    place.className = "place";
    place.textContent = String(index + 1);
    tr.append(place);
    const name = document.createElement("td");
    const link = document.createElement("a");
    link.href = escapeHash(country.iso2);
    link.textContent = country.name;
    link.addEventListener("click", (event) => {
      markCountryPick();
      if (location.hash === link.getAttribute("href")) {
        event.preventDefault();
        maybeJumpToCountry();
      }
    });
    name.append(link);
    if (country.coverage) {
      const note = document.createElement("span");
      note.className = "quiet";
      note.textContent = " · " + country.coverage;
      name.append(note);
    }
    tr.append(name);
    const grade = document.createElement("td");
    grade.className = "grade grade-" + String(country.confidence || "").toLowerCase();
    grade.textContent = country.confidence || "";
    grade.title = BADGE[country.confidence] || country.confidence || "";
    tr.append(grade);
    const cells = [
      [formatPct(country.continuity), "local"],
      [formatShift(country.shift), ""],
      [formatPct(country.traditional), "quiet"],
      [formatPct(country.foreign), "quiet"],
    ];
    for (const [text, className] of cells) {
      const td = document.createElement("td");
      td.textContent = text;
      if (className) td.className = className;
      tr.append(td);
    }
    body.append(tr);
  });
  table.append(thead, body);
  scroller.replaceChildren(table);
  if (reveal) revealCurrentRank();
  else scroller.scrollTop = kept;
}

function continentOf(country) {
  return (country && country.continent) || "europe";
}

function listedOnContinent(id) {
  if (!state.index || !state.index.countries) return 0;
  let count = 0;
  for (const country of state.index.countries) {
    if (continentOf(country) === id) count += 1;
  }
  return count;
}

function continentExposed(id) {
  if (id === "africa") return listedOnContinent("africa") >= 5;
  if (id === "north-america") return listedOnContinent("north-america") >= 1;
  return true;
}

function continentLabel(id) {
  if (id === "south-america") return "South America";
  if (id === "asia") return "Asia";
  if (id === "africa") return "Africa";
  if (id === "north-america") return "North America";
  return "Europe";
}

function activeMap() {
  if (state.continent === "south-america") return state.southAmerica;
  if (state.continent === "asia") return state.asia;
  if (state.continent === "africa") return state.africa;
  if (state.continent === "north-america") return state.northAmerica;
  return state.europe;
}

function renderContinents() {
  const host = $("continents");
  if (!host) return;
  if (!continentExposed(state.continent)) state.continent = "europe";
  host.hidden = false;
  host.replaceChildren();
  for (const [id, label] of [["europe", "Europe"], ["north-america", "North America"], ["south-america", "South America"], ["asia", "Asia"], ["africa", "Africa"]]) {
    if (!continentExposed(id)) continue;
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label;
    button.setAttribute("aria-pressed", state.continent === id ? "true" : "false");
    button.addEventListener("click", () => chooseContinent(id));
    host.append(button);
  }
}

function chooseContinent(id) {
  if (!continentExposed(id)) return;
  const here = state.index.countries.find((country) => country.iso2 === state.iso);
  if (here && continentOf(here) === id) {
    state.continent = id;
    renderMap();
    renderRank();
    return;
  }
  const featured = id === "europe" ? state.index.featured : null;
  const next = state.index.countries.find((country) => country.iso2 === featured && continentOf(country) === id)
    || state.index.countries.find((country) => continentOf(country) === id);
  if (!next) {
    state.continent = id;
    renderMap();
    renderRank();
    return;
  }
  location.hash = escapeHash(next.iso2);
}

function renderMap() {
  const svg = $("map");
  const note = $("map-note");
  renderContinents();
  const drawing = activeMap();
  const kicker = $("map-kicker");
  const label = continentLabel(state.continent);
  if (kicker) kicker.textContent = label;
  svg.setAttribute("aria-label", label + ". Choose a register.");
  if (!drawing) {
    note.textContent = "The map did not load. The ranking still opens a register.";
    return;
  }
  const ns = "http://www.w3.org/2000/svg";
  svg.setAttribute("viewBox", drawing.viewBox);
  const meet = state.continent === "south-america" || state.continent === "asia" || state.continent === "africa" || state.continent === "north-america";
  svg.setAttribute("preserveAspectRatio", meet ? "xMidYMid meet" : "none");
  const box = drawing.viewBox.split(/[\s,]+/).map(Number);
  if (box.length === 4 && box[2] > 0 && box[3] > 0) {
    svg.style.aspectRatio = box[2] + " / " + box[3];
  }
  svg.replaceChildren();
  for (const shape of drawing.shapes) {
    const iso = registerForShape(shape.id);
    const known = iso && state.index.countries.find((country) => country.iso2 === iso);
    const titleText = known ? known.name : shape.name;
    if (iso) {
      const hit = document.createElementNS(ns, "path");
      hit.setAttribute("d", shape.d);
      hit.setAttribute("class", "hit");
      const hitTitle = document.createElementNS(ns, "title");
      hitTitle.textContent = titleText;
      hit.append(hitTitle);
      hit.addEventListener("click", () => {
        selectRegister(iso);
      });
      svg.append(hit);
    }
    const path = document.createElementNS(ns, "path");
    path.setAttribute("d", shape.d);
    const title = document.createElementNS(ns, "title");
    title.textContent = titleText;
    path.append(title);
    if (!iso) path.setAttribute("class", "off");
    else path.setAttribute("class", iso === state.iso ? "on" : "live");
    svg.append(path);
  }
  note.textContent = drawing.note || "";
}

function setBadge(country) {
  const badge = $("badge");
  badge.textContent = BADGE[country.confidence] || country.confidence;
  badge.className = "pill " + country.confidence.toLowerCase();
  const grain = country.granularity === "quarter" ? "Quarter" : "Year";
  let label = country.series[0].period + "–" + country.series[country.series.length - 1].period + " · " + grain;
  if (country.coverage) label += " · " + country.coverage;
  $("grain").textContent = label;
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

function yearTicks(series) {
  const years = series.map((row) => Number(row.period));
  const span = years[years.length - 1] - years[0];
  const step = span > 80 ? 20 : span > 40 ? 10 : span > 16 ? 5 : 1;
  const last = years[years.length - 1];
  const ticks = [];
  for (let i = 0; i < series.length; i += 1) {
    const tooClose = i !== series.length - 1 && last - years[i] < step * 0.75;
    if (i === 0 || i === series.length - 1 || (years[i] % step === 0 && !tooClose)) ticks.push(i);
  }
  return ticks;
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
  if (!series.length) {
    const svg = $("chart");
    svg.replaceChildren();
    svg.dataset.count = "0";
    return;
  }
  const lines = chartLines(series);
  const svg = $("chart");
  const plot = svg.parentElement;
  const width = Math.max(640, Math.round(plot.clientWidth || 760));
  const height = Math.max(260, Math.round(plot.clientHeight || 420));
  const pad = { l: 46, r: 18, t: 14, b: 32 };
  const innerW = width - pad.l - pad.r;
  const innerH = height - pad.t - pad.b;
  const n = series.length;
  const xAt = (i) => pad.l + (n === 1 ? innerW / 2 : (i / (n - 1)) * innerW);
  const yAt = (share) => pad.t + (1 - Math.max(0, Math.min(100, share)) / 100) * innerH;
  const ns = "http://www.w3.org/2000/svg";
  svg.setAttribute("viewBox", "0 0 " + width + " " + height);
  svg.setAttribute("preserveAspectRatio", "xMidYMid meet");
  svg.replaceChildren();

  function el(name, attrs) {
    const node = document.createElementNS(ns, name);
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    return node;
  }

  function points(values, a, b) {
    const out = [];
    for (let i = a; i < b; i += 1) out.push([xAt(i), yAt(values[i])]);
    return out;
  }

  svg.append(el("rect", { x: "0", y: "0", width: String(width), height: String(height), fill: "transparent" }));

  for (const mark of [0, 20, 40, 60, 80, 100]) {
    const y = yAt(mark);
    svg.append(el("line", {
      x1: pad.l, x2: width - pad.r, y1: y, y2: y,
      stroke: "#d4af5a", "stroke-opacity": mark === 0 ? "0.55" : "0.22", "stroke-width": "1",
      "stroke-dasharray": mark === 0 ? "none" : "2 5",
    }));
    const label = el("text", {
      x: pad.l - 8, y: y + 4, "text-anchor": "end",
      "font-size": "12", "font-family": "ui-monospace, monospace", fill: "#a89b88",
    });
    label.textContent = String(mark);
    svg.append(label);
  }

  const segments = chartSegments(series);
  const active = state.yearIndex == null ? n - 1 : Math.max(0, Math.min(n - 1, state.yearIndex));
  for (const line of lines) {
    const group = el("g", { "data-line": line.id });
    group.setAttribute("data-values", line.values.map((value) => Number(value).toFixed(2)).join(","));
    if (state.highlight && state.highlight !== line.id) group.setAttribute("opacity", "0.14");
    const tail = line.kind === "tail";
    for (const [a, b] of segments) {
      if (b - a < 2) {
        if (b - a === 1 && !tail) {
          const y = yAt(line.values[a]);
          group.append(el("circle", {
            cx: xAt(a).toFixed(1), cy: y.toFixed(1), r: "3.5", fill: line.color,
          }));
        }
        continue;
      }
      const top = points(line.values, a, b);
      const linePath = top.map((point, index) => (index === 0 ? "M" : "L") + point[0].toFixed(1) + " " + point[1].toFixed(1)).join(" ");
      group.append(el("path", {
        d: linePath,
        fill: "none",
        stroke: line.color,
        "stroke-width": tail ? "1.15" : line.kind === "origin" ? "1.7" : "2.7",
        "stroke-linejoin": "round",
        "stroke-linecap": "round",
        "stroke-dasharray": tail ? "3 4" : "none",
      }));
    }
    if (n > 0) {
      group.append(el("circle", {
        class: "year-dot",
        cx: xAt(active).toFixed(1),
        cy: yAt(line.values[active]).toFixed(1),
        r: tail ? "3" : "4.5",
        fill: line.color,
        stroke: "#0c100e",
        "stroke-width": "1.5",
      }));
    }
    svg.append(group);
  }

  const quarterly = series.some((row) => row.period.indexOf("-Q") !== -1);
  const ticks = quarterly ? quarterTicks(series) : yearTicks(series);
  const seen = new Set();
  for (const index of ticks) {
    if (seen.has(index)) continue;
    seen.add(index);
    const label = el("text", {
      x: xAt(index), y: height - 8,
      "text-anchor": index === 0 ? "start" : index === n - 1 ? "end" : "middle",
      "font-size": "13", "font-family": "ui-monospace, monospace", fill: "#c8bfae",
    });
    label.textContent = quarterly ? series[index].period.slice(0, 4) : series[index].period;
    svg.append(label);
  }

  svg.append(el("line", {
    id: "cursor",
    x1: xAt(active), x2: xAt(active), y1: pad.t, y2: pad.t + innerH,
    stroke: "#ebe4d6",
    "stroke-width": "1",
    "stroke-dasharray": "3 4",
    "stroke-opacity": "0.85",
  }));

  svg.dataset.padLeft = String(pad.l);
  svg.dataset.padTop = String(pad.t);
  svg.dataset.innerW = String(innerW);
  svg.dataset.innerH = String(innerH);
  svg.dataset.count = String(n);
}

function moveCursor(index) {
  const svg = $("chart");
  const count = Number(svg.dataset.count);
  if (!count) return;
  const padLeft = Number(svg.dataset.padLeft);
  const padTop = Number(svg.dataset.padTop);
  const innerW = Number(svg.dataset.innerW);
  const innerH = Number(svg.dataset.innerH);
  const x = padLeft + (count === 1 ? innerW / 2 : (index / (count - 1)) * innerW);
  const cursor = svg.querySelector("#cursor");
  if (cursor) {
    cursor.setAttribute("x1", x);
    cursor.setAttribute("x2", x);
  }
  for (const group of svg.querySelectorAll("[data-values]")) {
    const share = Math.max(0, Math.min(100, Number(group.dataset.values.split(",")[index] || 0)));
    const y = padTop + (1 - share / 100) * innerH;
    const dot = group.querySelector(".year-dot");
    if (!dot) continue;
    dot.setAttribute("cx", x.toFixed(1));
    dot.setAttribute("cy", y.toFixed(1));
  }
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

function readoutKey() {
  const series = activeSeries();
  const first = series[0] ? series[0].period : "";
  const last = series.length ? series[series.length - 1].period : "";
  return [
    state.iso || "",
    state.sex || "",
    state.highlight || "",
    state.script || "",
    first,
    last,
    series.length,
  ].join("|");
}

function renderReadout(index) {
  const series = activeSeries();
  if (!series.length) {
    state.yearIndex = null;
    state.readoutKey = "";
    state.readoutPeriod = "";
    $("readout").replaceChildren();
    const host = $("score");
    host.replaceChildren();
    const title = document.createElement("h2");
    title.textContent = "Continuity";
    const meta = document.createElement("p");
    meta.className = "score-meta";
    meta.textContent = "No published year in this range.";
    host.append(title, meta);
    return;
  }
  index = Math.max(0, Math.min(series.length - 1, index == null ? series.length - 1 : index));
  const key = readoutKey();
  const period = series[index].period;
  if (state.readoutKey === key && state.readoutPeriod === period && $("readout").childElementCount) {
    state.yearIndex = index;
    moveCursor(index);
    return;
  }
  const row = series[index];
  state.yearIndex = index;
  state.readoutKey = key;
  state.readoutPeriod = period;
  moveCursor(index);
  const host = $("readout");
  host.replaceChildren();
  const title = document.createElement("h2");
  title.textContent = formatPeriod(row.period);
  host.append(title);
  for (const { line, value } of linesAt(series, index)) {
    if (value <= 0) continue;
    const item = document.createElement("div");
    item.className = "row";
    if (state.highlight && state.highlight !== line.id) item.style.opacity = "0.35";
    const swatch = document.createElement("i");
    swatch.className = "swatch";
    swatch.style.background = line.color;
    const name = document.createElement("span");
    name.className = "name";
    name.textContent = line.label;
    const pct = document.createElement("span");
    pct.className = "pct";
    pct.textContent = formatLineShare(value);
    item.append(swatch, name, pct);
    const leaders = lineLeaders(row, line).slice(0, 3);
    if (leaders.length) {
      const who = document.createElement("p");
      who.className = "who";
      who.textContent = leaders.map((leader) => displayName(leader.name) + " " + formatLeader(leader)).join(" · ");
      item.append(who);
    }
    host.append(item);
  }
  const births = document.createElement("p");
  births.className = "births";
  births.textContent = publishedLine(state.country, row, state.sex);
  host.append(births);
  renderScore();
}

function placeTip(tip, event) {
  const pad = 16;
  const box = tip.getBoundingClientRect();
  let x = event.clientX + pad;
  let y = event.clientY + pad;
  if (x + box.width > window.innerWidth - 8) x = event.clientX - box.width - pad;
  if (y + box.height > window.innerHeight - 8) y = event.clientY - box.height - pad;
  tip.style.left = Math.max(8, x) + "px";
  tip.style.top = Math.max(8, y) + "px";
}

function renderTip(index, event) {
  const series = activeSeries();
  const row = series[index];
  const tip = $("tip");
  tip.replaceChildren();
  const year = document.createElement("p");
  year.className = "tip-year";
  year.textContent = formatPeriod(row.period);
  tip.append(year);
  for (const { line, value } of linesAt(series, index)) {
    if (value <= 0) continue;
    const item = document.createElement("div");
    item.className = "tip-row";
    if (state.highlight && state.highlight !== line.id) item.style.opacity = "0.4";
    const swatch = document.createElement("i");
    swatch.style.background = line.color;
    const name = document.createElement("span");
    name.textContent = line.label;
    const pct = document.createElement("b");
    pct.textContent = formatLineShare(value);
    item.append(swatch, name, pct);
    tip.append(item);
  }
  const births = document.createElement("p");
  births.className = "tip-births";
  births.textContent = publishedLine(state.country, row, "");
  tip.append(births);
  tip.hidden = false;
  placeTip(tip, event);
}

function renderScore() {
  const series = activeSeries();
  const opening = localShare(series[0]);
  const latest = localShare(series[series.length - 1]);
  const shift = Math.round((latest - opening) * 10) / 10;
  const host = $("score");
  host.replaceChildren();
  const head = document.createElement("div");
  head.className = "score-head";
  const title = document.createElement("h2");
  title.textContent = "Continuity";
  const meta = document.createElement("p");
  meta.className = "score-meta";
  meta.textContent =
    formatPeriod(series[series.length - 1].period) +
    " · opened " + formatPct(opening) +
    " in " + formatPeriod(series[0].period) +
    " · " + formatShift(shift);
  head.append(title, meta);
  const num = document.createElement("p");
  num.className = "score-num";
  num.textContent = formatPct(latest);
  host.append(head, num);
}

function renderLegend() {
  const host = $("legend");
  host.replaceChildren();
  const series = activeSeries();
  for (const line of chartLines(series)) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "swatch-btn";
    button.setAttribute("aria-pressed", state.highlight === line.id ? "true" : "false");
    const swatch = document.createElement("i");
    swatch.className = "swatch";
    swatch.style.background = line.color;
    button.append(swatch, document.createTextNode(line.label));
    button.addEventListener("click", () => {
      state.highlight = state.highlight === line.id ? null : line.id;
      drawChart();
      renderLegend();
      renderReadout(state.yearIndex == null ? series.length - 1 : state.yearIndex);
    });
    host.append(button);
  }
}

function renderTable() {
  const summary = $("year-summary");
  const series = activeSeries();
  const full = sexSeries();
  if (summary) {
    summary.textContent = series.length && full.length && series.length === full.length
      ? "Every year"
      : "Years " + state.yearFrom + "–" + state.yearTo;
  }
  const table = document.createElement("table");
  if (!series.length) {
    $("table").replaceChildren();
    return;
  }
  const keys = ORDER.filter((key) => key !== "unclassified" || series.some((row) => Number(row[key]) > 0));
  const head = document.createElement("tr");
  const yearTh = document.createElement("th");
  yearTh.textContent = "Period";
  head.append(yearTh);
  for (const key of keys) {
    const th = document.createElement("th");
    th.textContent = LABELS[key];
    head.append(th);
  }
  const thead = document.createElement("thead");
  thead.append(head);
  const body = document.createElement("tbody");
  for (const row of series) {
    const tr = document.createElement("tr");
    const year = document.createElement("td");
    year.textContent = formatPeriod(row.period);
    tr.append(year);
    for (const key of keys) {
      const td = document.createElement("td");
      td.textContent = formatLineShare(row[key]);
      tr.append(td);
    }
    body.append(tr);
  }
  table.append(thead, body);
  $("table").replaceChildren(table);
}

function renderSources(country) {
  $("source-name").textContent = country.name;
  const grain = country.granularity === "quarter" ? "Quarter" : "Year";
  let kicker =
    (BADGE[country.confidence] || country.confidence) + " · " +
    country.series[0].period + "–" + country.series[country.series.length - 1].period +
    " · " + grain;
  if (country.coverage) kicker += " · " + country.coverage;
  $("source-kicker").textContent = kicker;
  $("source-vintage").textContent = country.vintage_note || "";
  const method = $("method");
  method.className = "method";
  method.replaceChildren();
  for (const paragraph of country.methodology) {
    const p = document.createElement("p");
    p.textContent = paragraph;
    method.append(p);
  }
  const rules = [state.index.bar_rule, country.confidence_note];
  if (country.gaps && country.gaps.length) {
    rules.unshift("Missing, and not estimated: " + country.gaps.join(", ") + ".");
  }
  for (const text of rules) {
    if (!text) continue;
    const p = document.createElement("p");
    p.textContent = text;
    method.append(p);
  }
  const across = document.createElement("p");
  across.textContent = "Across countries, on Names, matches every name printed in a chosen register’s covered years. The years sit beside the name. Capitals and accents are folded. C and K count as a close spelling. Japan also uses a sourced reading for that spelling. L and R meet between a Japanese reading and a Latin spelling. A name present in every chosen country ranks above a name missing from one. In All, a match stays within girls or within boys. The score uses presence, the share of the published list, and how recent the last printed year is. A top or a floor is not every birth.";
  method.append(across);
  const list = $("sources");
  list.replaceChildren();
  for (const source of country.sources) {
    const item = document.createElement("li");
    const link = document.createElement("a");
    link.textContent = source.label;
    const href = safeSourceUrl(source.url);
    if (href) {
      link.href = href;
      link.rel = "noopener noreferrer";
      link.target = "_blank";
    }
    item.append(link);
    list.append(item);
  }
  renderTable();
}

function scriptCountry() {
  return state.iso === "JP" || state.iso === "CN" || state.iso === "KR";
}

function scriptChoices() {
  if (state.iso === "KR") return [["kanji", "Hangul"], ["romaji", "Romaji"]];
  return [["kanji", "Kanji"], ["romaji", "Romaji"]];
}

function sexNote() {
  if (state.country && state.country.sex_from_name) {
    return "Sex is read from the spelling. This register does not publish it.";
  }
  return "";
}

function sexAvailable() {
  const extra = (state.country && state.country.by_sex) || {};
  return !!(extra.girls && extra.girls.length && extra.boys && extra.boys.length);
}

function renderSex() {
  const hosts = [$("sexes"), $("names-sexes")].filter(Boolean);
  const across = state.view === "names" && state.nameScope === "across";
  const available = across ? true : sexAvailable();
  const deduced = across ? acrossSexNote() : sexNote();
  if (!available) state.sex = "all";
  for (const host of hosts) {
    host.replaceChildren();
    host.hidden = false;
    host.title = available ? deduced : "This file does not split girls and boys.";
    for (const [value, label] of [["all", "All"], ["girls", "Girls"], ["boys", "Boys"]]) {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = label;
      const off = !available && value !== "all";
      button.disabled = off;
      button.setAttribute("aria-pressed", state.sex === value ? "true" : "false");
      if (off) button.title = "This file does not split girls and boys.";
      else if (deduced && value !== "all") button.title = deduced;
      button.addEventListener("click", () => {
        if (off || state.sex === value) return;
        const shown = activeSeries();
        const current = shown[state.yearIndex == null ? shown.length - 1 : state.yearIndex];
        state.sex = value;
        const next = activeSeries();
        const kept = current ? next.findIndex((row) => row.period === current.period) : -1;
        state.yearIndex = kept >= 0 ? kept : Math.max(0, next.length - 1);
        $("tip").hidden = true;
        drawChart();
        renderSex();
        renderLegend();
        renderReadout(state.yearIndex);
        renderTable();
        if (state.view === "names") renderNames();
      });
      host.append(button);
    }
  }
}

function renderScript() {
  const on = scriptCountry() && !(state.view === "names" && state.nameScope === "across");
  if (!on) state.script = "kanji";
  const hosts = [$("scripts"), $("names-scripts")].filter(Boolean);
  for (const host of hosts) {
    host.replaceChildren();
    host.hidden = !on;
    host.setAttribute("aria-label", "Script");
    if (!on) continue;
    for (const [value, label] of scriptChoices()) {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = label;
      button.setAttribute("aria-pressed", state.script === value ? "true" : "false");
      button.addEventListener("click", () => {
        if (state.script === value) return;
        state.script = value;
        renderScript();
        renderReadout(state.yearIndex);
        if (state.view === "names") renderNames();
      });
      host.append(button);
    }
  }
  const note = $("script-note");
  if (note) {
    note.hidden = true;
    note.textContent = "";
  }
}

function readingLabel(name) {
  if (state.script !== "romaji" || !scriptCountry()) return "";
  const readings = state.readings;
  if (!readings) return "";
  const key = state.sex === "girls" ? "g" : state.sex === "boys" ? "b" : "all";
  const table = readings[key];
  return (table && table[name]) || (readings.all && readings.all[name]) || "";
}

function printedReadings(name) {
  const readings = state.readings;
  if (!readings || !scriptCountry()) return [];
  if (state.sex === "girls") return [readings.g && readings.g[name]];
  if (state.sex === "boys") return [readings.b && readings.b[name]];
  return [readings.all && readings.all[name], readings.g && readings.g[name], readings.b && readings.b[name]];
}

function displayName(name, printed) {
  if (String(name || "").trim().toUpperCase() === "NOMBRE UNICO") return "Once-only spellings";
  const gloss = printed ? "" : readingLabel(name);
  if (gloss) return gloss;
  const text = String(name || "");
  const letters = [...text].filter((ch) => /\p{L}/u.test(ch));
  if (!letters.length || letters.some((ch) => ch !== ch.toUpperCase())) return text;
  let capital = true;
  let out = "";
  const turkish = /[İıŞşĞğÜüÖöÇç]/.test(text);
  for (const ch of text) {
    if (/\p{L}/u.test(ch)) {
      let lower = ch.toLocaleLowerCase("und");
      if (ch === "İ") lower = "i";
      else if (turkish && ch === "I") lower = "ı";
      out += capital ? ch.toLocaleUpperCase("und") : lower;
      capital = false;
    } else {
      out += ch;
      if (ch === " " || ch === "-" || ch === "/") capital = true;
    }
  }
  return out;
}

function foldName(name) {
  return String(name || "")
    .trim()
    .toUpperCase()
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .replaceAll("Œ", "OE")
    .replaceAll("Æ", "AE");
}

function listPhrase(country) {
  if (country.figures === "weights") return "the published " + (country.coverage || "list");
  if (country.coverage) return "the published " + country.coverage;
  return "the published list";
}

function shareText(count, total) {
  if (!total || count <= 0) return "0.0%";
  const share = Math.round((count * 1000) / total) / 10;
  if (share < 0.1) return "<0.1%";
  return share.toFixed(1) + "%";
}

function rosterView() {
  const roster = state.roster;
  if (!roster || !Array.isArray(roster.names)) return null;
  const want = state.sex === "girls" ? "g" : state.sex === "boys" ? "b" : null;
  const merged = new Map();
  let total = 0;
  for (const row of roster.names) {
    const name = row[0];
    const count = row[1];
    const sexCode = row[2];
    const cat = row[3];
    const origin = row[4] || "";
    if (want && sexCode !== want) continue;
    if (!name || count <= 0) continue;
    total += count;
    const prev = merged.get(name);
    if (prev) prev.count += count;
    else merged.set(name, { name, count, cat, origin });
  }
  return { year: roster.year, total, rows: [...merged.values()] };
}

function yearView() {
  const latest = rosterView();
  if (!latest) return null;
  const tracks = state.tracks;
  const year = selectedNameYear();
  if (!tracks || tracks.missing || year == null || year === latest.year) return latest;
  const index = tracks.years.indexOf(year);
  if (index < 0) return latest;
  const rows = [];
  for (const [name, entry] of tracks.byName) {
    let count = 0;
    let present = false;
    if (state.sex !== "boys" && entry.g.has(index)) {
      count += entry.g.get(index);
      present = true;
    }
    if (state.sex !== "girls" && entry.b.has(index)) {
      count += entry.b.get(index);
      present = true;
    }
    if (!present || count <= 0) continue;
    rows.push({ name, count, cat: entry.cat, origin: entry.origin || "" });
  }
  const girls = Number(tracks.g[index]) || 0;
  const boys = Number(tracks.b[index]) || 0;
  const total = state.sex === "girls" ? girls : state.sex === "boys" ? boys : girls + boys;
  return { year, total, rows };
}

function inStock(row, stock) {
  if (stock === "local") return row.cat === "traditional" || row.cat === "modern" || row.cat === "regional";
  if (String(stock).startsWith("origin:")) return row.cat === "foreign" && row.origin === stock.slice(7);
  return row.cat === stock;
}

function inBand(count, total, band) {
  const share = total ? (count * 100) / total : 0;
  if (band === "common") return share >= 0.5;
  if (band === "present") return share >= 0.1 && share < 0.5;
  return share > 0 && share < 0.1;
}

function placeLine(country, item, total, year) {
  const kind = LABELS[item.cat] || item.cat;
  const origin = item.cat === "foreign" && item.origin ? " · " + item.origin : "";
  const share = shareText(item.count, total) + " of " + listPhrase(country);
  if (country.figures === "weights") return share + " · " + kind + origin + " · " + year;
  const who = peopleWord(country);
  return share + " · " + kind + origin + " · " + formatInt(item.count) + " " + who + " · " + year;
}

function canFavourite(name) {
  return !!name && String(name).trim().toUpperCase() !== "NOMBRE UNICO";
}

function favStorage() {
  try {
    const probe = FAV_KEY + ".probe";
    localStorage.setItem(probe, "1");
    localStorage.removeItem(probe);
    return localStorage;
  } catch (error) {
    return null;
  }
}

function cleanFavourites(raw) {
  const list = Array.isArray(raw) ? raw : raw && Array.isArray(raw.names) ? raw.names : [];
  const seen = new Set();
  const out = [];
  for (const item of list) {
    if (!item || typeof item.iso !== "string" || typeof item.name !== "string") continue;
    const iso = item.iso.toUpperCase();
    const name = item.name;
    if (!/^[A-Z0-9-]{2,12}$/.test(iso) || !canFavourite(name)) continue;
    const key = iso + "\t" + name;
    if (seen.has(key)) continue;
    seen.add(key);
    out.push({ iso, name });
  }
  return out;
}

function loadFavourites() {
  const store = favStorage();
  if (!store) {
    favStore = "memory";
    return;
  }
  favStore = "local";
  try {
    const raw = store.getItem(FAV_KEY);
    state.favourites = raw ? cleanFavourites(JSON.parse(raw)) : [];
  } catch (error) {
    state.favourites = [];
  }
}

function saveFavourites() {
  const store = favStorage();
  if (!store) {
    favStore = "memory";
    return;
  }
  try {
    store.setItem(FAV_KEY, JSON.stringify(state.favourites));
    favStore = "local";
  } catch (error) {
    favStore = "memory";
  }
}

function isFavourite(iso, name) {
  return state.favourites.some((item) => item.iso === iso && item.name === name);
}

function setFavourite(iso, name, on) {
  if (!iso || !canFavourite(name)) return;
  const kept = state.favourites.filter((item) => !(item.iso === iso && item.name === name));
  state.favourites = on ? [...kept, { iso, name }] : kept;
}

function toggleFavourite(iso, name) {
  setFavourite(iso, name, !isFavourite(iso, name));
  saveFavourites();
  refreshFavouriteMarks();
}

function favButton(iso, name) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "fav-btn";
  const on = isFavourite(iso, name);
  const label = displayName(name);
  button.setAttribute("aria-pressed", on ? "true" : "false");
  button.setAttribute("aria-label", (on ? "Remove " : "Save ") + label + " as a favourite");
  button.textContent = on ? "★" : "☆";
  button.addEventListener("click", (event) => {
    event.preventDefault();
    event.stopPropagation();
    toggleFavourite(iso, name);
  });
  return button;
}

function acrossPrintedName(part, label) {
  const hit = part && part.hit;
  if (!hit) return "";
  const want = foldName(label);
  const printed = hit.parts || [];
  const exact = printed.find((item) => canFavourite(item.name) && (foldName(item.name) === want || foldName(item.printed) === want));
  if (exact) return exact.name;
  const ranked = [...printed].sort((a, b) => (b.count || 0) - (a.count || 0));
  for (const item of ranked) {
    if (canFavourite(item.name)) return item.name;
  }
  for (const name of hit.names || []) {
    if (canFavourite(name)) return name;
  }
  return "";
}

function acrossFavTargets(row) {
  const targets = [];
  const seen = new Set();
  for (const part of row.parts || []) {
    const iso = part.view && part.view.iso;
    const name = acrossPrintedName(part, row.label);
    if (!iso || !name) continue;
    const key = iso + "\t" + name;
    if (seen.has(key)) continue;
    seen.add(key);
    targets.push({ iso, name });
  }
  return targets;
}

function acrossFavButton(row) {
  const targets = acrossFavTargets(row);
  const button = document.createElement("button");
  button.type = "button";
  button.className = "fav-btn";
  const on = targets.length > 0 && targets.every((item) => isFavourite(item.iso, item.name));
  button.setAttribute("aria-pressed", on ? "true" : "false");
  button.setAttribute("aria-label", (on ? "Remove " : "Save ") + row.label + " as a favourite");
  button.textContent = on ? "★" : "☆";
  button.disabled = !targets.length;
  button.addEventListener("click", (event) => {
    event.preventDefault();
    event.stopPropagation();
    if (!targets.length) return;
    for (const item of targets) setFavourite(item.iso, item.name, !on);
    saveFavourites();
    refreshFavouriteMarks();
  });
  return button;
}

function refreshFavouriteMarks() {
  if (state.view !== "names" || !state.country) {
    renderFavourites();
    return;
  }
  if (state.nameScope === "across") renderAcross();
  else {
    const view = yearView();
    if (state.namePick && view) {
      paintResult($("name-result"), state.namePick.name, focusLine(state.country, state.namePick, view));
    }
    paintCompare();
    renderTop();
  }
  renderFavourites();
}

function renderFavourites() {
  const host = $("name-favs");
  if (!host) return;
  const show = state.view === "names" && !!state.country;
  host.hidden = !show;
  if (!show) {
    host.replaceChildren();
    return;
  }
  host.replaceChildren();
  const head = document.createElement("div");
  head.className = "fav-block";
  const kicker = document.createElement("p");
  kicker.className = "kicker";
  kicker.textContent = "Favourites";
  head.append(kicker);
  if (favStore !== "local") {
    const note = document.createElement("span");
    note.className = "fav-note";
    note.textContent = "Saved on this page only.";
    head.append(note);
  }
  const list = document.createElement("div");
  list.className = "fav-list";
  list.setAttribute("role", "list");
  if (!state.favourites.length) {
    const empty = document.createElement("span");
    empty.className = "fav-empty";
    empty.textContent = "None saved";
    list.append(empty);
  } else {
    for (const item of state.favourites) {
      const chip = document.createElement("span");
      chip.className = "fav-chip";
      chip.setAttribute("role", "listitem");
      const open = document.createElement("button");
      open.type = "button";
      open.className = "fav-open";
      const country = listedCountry(item.iso);
      open.textContent = displayName(item.name) + " · " + (country ? country.name : item.iso);
      open.addEventListener("click", () => openFavourite(item, false));
      chip.append(open);
      const canCompare = state.nameScope === "one" && state.namePick && state.iso === item.iso && state.namePick.name !== item.name;
      if (canCompare) {
        const compare = document.createElement("button");
        compare.type = "button";
        compare.className = "fav-compare";
        compare.textContent = "Compare";
        compare.addEventListener("click", () => openFavourite(item, true));
        chip.append(compare);
      }
      const remove = document.createElement("button");
      remove.type = "button";
      remove.className = "fav-remove";
      remove.setAttribute("aria-label", "Remove " + displayName(item.name) + " from favourites");
      remove.textContent = "×";
      remove.addEventListener("click", () => toggleFavourite(item.iso, item.name));
      chip.append(remove);
      list.append(chip);
    }
  }
  head.append(list);
  host.append(head);
  const near = closeFavouriteNames();
  if (near.length) host.append(renderCloseFavourites(near));
}

function editDistance(a, b) {
  const aa = [...String(a || "")];
  const bb = [...String(b || "")];
  const n = aa.length;
  const m = bb.length;
  if (!n) return m;
  if (!m) return n;
  let prev = Array.from({ length: m + 1 }, (_, index) => index);
  for (let i = 1; i <= n; i++) {
    const cur = [i];
    for (let j = 1; j <= m; j++) {
      const cost = aa[i - 1] === bb[j - 1] ? 0 : 1;
      cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost);
    }
    prev = cur;
  }
  return prev[m];
}

function spellingKeys(name) {
  const keys = new Set();
  const plain = closeKey(name);
  if (plain) keys.add(plain);
  for (const reading of printedReadings(name)) {
    const key = reading ? closeKey(reading) : "";
    if (key) keys.add(key);
  }
  return [...keys];
}

function spellingGap(a, b) {
  let best = Infinity;
  const left = spellingKeys(a);
  const right = spellingKeys(b);
  for (const ka of left) {
    for (const kb of right) {
      if (ka === kb) return 0;
      best = Math.min(best, editDistance(ka, kb));
    }
  }
  return best;
}

function sharePoints(a, b) {
  const high = Math.max(a, b);
  const low = Math.max(Math.min(a, b), 0.001);
  const ratio = high / low;
  if (ratio <= 1.5) return 3;
  if (ratio <= 2.5) return 2;
  if (ratio <= 4) return 1;
  return 0;
}

function namePointsFor(name, sex) {
  const tracks = state.tracks;
  if (!tracks || tracks.missing) return null;
  const entry = tracks.byName.get(name);
  if (!entry) return [];
  const series = sex === "g" ? entry.g : entry.b;
  const totals = sex === "g" ? tracks.g : tracks.b;
  const points = [];
  for (let i = 0; i < tracks.years.length; i++) {
    if (!series.has(i)) continue;
    const count = series.get(i);
    const total = Number(totals[i]) || 0;
    if (!total || count <= 0) continue;
    points.push({
      year: tracks.years[i],
      share: Math.round((count * 1000) / total) / 10,
    });
  }
  return points;
}

function nameTrendFor(name, sex) {
  const points = namePointsFor(name, sex);
  if (!points || points.length < 2) return 0;
  return Math.round((points[points.length - 1].share - points[0].share) * 10) / 10;
}

function trendPoints(a, b) {
  if (Math.abs(a) < 0.1 && Math.abs(b) < 0.1) return 2;
  if (a === 0 || b === 0) return 0;
  if (Math.sign(a) !== Math.sign(b)) return 0;
  return Math.abs(a - b) <= 0.3 ? 2 : 1;
}

function closePool() {
  const roster = state.roster;
  if (!roster || !Array.isArray(roster.names)) return null;
  const want = state.sex === "girls" ? "g" : state.sex === "boys" ? "b" : null;
  const totals = { g: 0, b: 0 };
  const merged = new Map();
  for (const row of roster.names) {
    const name = row[0];
    const count = row[1];
    const sex = row[2];
    const cat = row[3];
    const origin = row[4] || "";
    if (want && sex !== want) continue;
    if (!name || count <= 0 || (sex !== "g" && sex !== "b")) continue;
    totals[sex] += count;
    const key = name + "\t" + sex;
    const prev = merged.get(key);
    if (prev) prev.count += count;
    else merged.set(key, { name, count, sex, cat, origin });
  }
  return { rows: [...merged.values()], totals };
}

function closeShare(row, pool) {
  const total = pool.totals[row.sex] || 0;
  return total ? (row.count * 100) / total : 0;
}

function inUse(share) {
  return share >= 0.1;
}

function favouriteFolds() {
  const folds = new Set();
  for (const item of state.favourites) {
    const folded = foldName(item.name);
    if (folded) folds.add(folded);
  }
  return folds;
}

function closeSeeds(pool) {
  const seeds = [];
  const seen = new Set();
  for (const item of state.favourites) {
    const folded = foldName(item.name);
    let matches = pool.rows.filter((row) => row.name === item.name);
    if (!matches.length) matches = pool.rows.filter((row) => foldName(row.name) === folded);
    if (!matches.length) {
      matches = pool.rows.filter((row) => printedReadings(row.name).some((value) => value && foldName(value) === folded));
    }
    if (!matches.length) continue;
    matches.sort((a, b) => b.count - a.count || a.name.localeCompare(b.name));
    const row = matches[0];
    const key = row.name + "\t" + row.sex;
    if (seen.has(key) || !canFavourite(row.name)) continue;
    seen.add(key);
    seeds.push(row);
  }
  return seeds;
}

function spellingNeighbour(seed, cand) {
  if (seed.sex !== cand.sex) return false;
  if (foldName(seed.name) === foldName(cand.name)) return false;
  const gap = spellingGap(seed.name, cand.name);
  if (gap === 0) return true;
  const shorter = Math.min(closeKey(seed.name).length, closeKey(cand.name).length);
  return gap === 1 && shorter >= 4;
}

function styleScore(seed, cand, seedShare, candShare, seedTrend, candTrend) {
  if (seed.sex !== cand.sex || seed.cat !== cand.cat) return null;
  if (seed.cat === "foreign" && seed.origin && cand.origin && seed.origin !== cand.origin) return null;
  if (!inUse(candShare)) return null;
  const share = sharePoints(seedShare, candShare);
  if (share < 2) return null;
  const trend = trendPoints(seedTrend, candTrend);
  const origin = seed.cat === "foreign" && seed.origin && seed.origin === cand.origin ? 2 : 0;
  return cand.count + share * 20 + trend * 10 + origin * 10;
}

function closeFavouriteNames() {
  if (!state.favourites.length || state.nameScope !== "one" || !state.country) return [];
  const pool = closePool();
  if (!pool || !pool.rows.length) return [];
  const seeds = closeSeeds(pool);
  if (!seeds.length) return [];
  const taken = favouriteFolds();
  const seedMeta = seeds.map((row) => ({
    row,
    share: closeShare(row, pool),
    trend: nameTrendFor(row.name, row.sex),
  }));
  const styleBySeed = seedMeta.map(() => []);
  const spelling = [];
  for (const cand of pool.rows) {
    if (!canFavourite(cand.name) || taken.has(foldName(cand.name)) || isFavourite(state.iso, cand.name)) continue;
    const candShare = closeShare(cand, pool);
    const candTrend = nameTrendFor(cand.name, cand.sex);
    let styled = false;
    let bestSpell = null;
    seedMeta.forEach((seed, index) => {
      const score = styleScore(seed.row, cand, seed.share, candShare, seed.trend, candTrend);
      if (score != null) {
        styled = true;
        styleBySeed[index].push({
          row: cand,
          score,
          reason: "same style as " + displayName(seed.row.name),
        });
      }
      if (inUse(candShare) && spellingNeighbour(seed.row, cand)) {
        const spellScore = cand.count + (closeKey(seed.row.name) === closeKey(cand.name) ? 100000 : 0);
        if (!bestSpell || spellScore > bestSpell.score) {
          bestSpell = {
            row: cand,
            score: spellScore,
            reason: "similar spelling",
          };
        }
      }
    });
    if (!styled && bestSpell) spelling.push(bestSpell);
  }
  for (const list of styleBySeed) {
    list.sort((a, b) => b.score - a.score || b.row.count - a.row.count || a.row.name.localeCompare(b.row.name));
  }
  spelling.sort((a, b) => b.score - a.score || b.row.count - a.row.count || a.row.name.localeCompare(b.row.name));
  const out = [];
  const keys = new Set();
  const take = (item) => {
    const key = foldName(item.row.name) || item.row.name;
    if (keys.has(key)) return false;
    keys.add(key);
    out.push(item);
    return true;
  };
  const cursor = styleBySeed.map(() => 0);
  let added = true;
  while (out.length < 5 && added) {
    added = false;
    for (let i = 0; i < styleBySeed.length && out.length < 5; i++) {
      while (cursor[i] < styleBySeed[i].length) {
        const item = styleBySeed[i][cursor[i]++];
        if (take(item)) {
          added = true;
          break;
        }
      }
    }
  }
  let spellingKept = 0;
  for (const item of spelling) {
    if (spellingKept >= 2 || out.length >= 7) break;
    if (take(item)) spellingKept += 1;
  }
  added = true;
  while (out.length < 7 && added) {
    added = false;
    for (let i = 0; i < styleBySeed.length && out.length < 7; i++) {
      while (cursor[i] < styleBySeed[i].length) {
        const item = styleBySeed[i][cursor[i]++];
        if (take(item)) {
          added = true;
          break;
        }
      }
    }
  }
  return out;
}

function renderCloseFavourites(near) {
  const block = document.createElement("div");
  block.className = "fav-near";
  const kicker = document.createElement("p");
  kicker.className = "kicker";
  kicker.textContent = "Close";
  kicker.title = "Close keeps the sex of the favourite and ranks names of the same style.";
  block.append(kicker);
  const list = document.createElement("div");
  list.className = "fav-list";
  list.setAttribute("role", "list");
  for (const item of near) {
    const chip = document.createElement("span");
    chip.className = "fav-chip fav-near-chip";
    chip.setAttribute("role", "listitem");
    const open = document.createElement("button");
    open.type = "button";
    open.className = "fav-open";
    open.textContent = displayName(item.row.name);
    open.addEventListener("click", () => openFavourite({ iso: state.iso, name: item.row.name }, false));
    const why = document.createElement("span");
    why.className = "fav-why";
    why.textContent = item.reason;
    chip.append(open, why);
    if (state.iso && canFavourite(item.row.name)) chip.append(favButton(state.iso, item.row.name));
    list.append(chip);
  }
  block.append(list);
  return block;
}

function findFavouriteRow(name) {
  const view = rosterView();
  if (!view) return null;
  const exact = view.rows.find((row) => row.name === name);
  if (exact) return exact;
  const found = findRosterNames(name);
  return found[0] || null;
}

function applyPendingOpen() {
  const pending = state.pendingOpen;
  if (!pending || pending.iso !== state.iso || state.view !== "names" || state.nameScope !== "one") return;
  state.pendingOpen = null;
  const view = rosterView();
  const shown = yearView();
  if (!view || !shown || !state.country) return;
  const row = findFavouriteRow(pending.name);
  if (!row) {
    state.namePick = null;
    state.nameCompare = null;
    paintResult($("name-result"), "", displayName(pending.name) + " is not in " + listPhrase(state.country) + " for " + view.year + ".");
    $("name-evol").replaceChildren();
    hideCompare();
    renderTop();
    return;
  }
  if (pending.compare && state.namePick && state.namePick.name !== row.name) {
    const field = $("name-compare-query");
    if (field) field.value = displayName(row.name);
    lookupCompare();
    return;
  }
  selectName(row, shown);
}

function openFavourite(item, asCompare) {
  if (!item || !item.iso || !item.name) return;
  const keepPick = asCompare && state.iso === item.iso && state.namePick && state.view === "names" && state.nameScope === "one";
  state.nameScope = "one";
  state.pendingOpen = { iso: item.iso, name: item.name, compare: !!asCompare && !!keepPick };
  if (state.sex !== "all") state.sex = "all";
  const next = "#/" + item.iso + "/names";
  if (location.hash !== next) {
    location.hash = next;
    return;
  }
  if (state.iso !== item.iso || !state.country) {
    show(item.iso);
    return;
  }
  applyView();
}

function paintResult(host, name, line) {
  host.replaceChildren();
  if (!line) return;
  if (name) {
    const head = document.createElement("span");
    head.className = "name-result-head";
    const strong = document.createElement("strong");
    strong.textContent = displayName(name);
    head.append(strong);
    if (state.iso && canFavourite(name)) head.append(favButton(state.iso, name));
    host.append(head);
  }
  host.append(document.createTextNode(line));
}

function indexTracks(raw) {
  const byName = new Map();
  for (const row of raw.rows || []) {
    const name = row[0];
    const sex = row[1];
    let entry = byName.get(name);
    if (!entry) {
      entry = { g: new Map(), b: new Map(), cat: row[2], origin: row[3] || "" };
      byName.set(name, entry);
    }
    const dest = sex === "g" ? entry.g : entry.b;
    for (let i = 4; i < row.length; i += 2) dest.set(row[i], row[i + 1]);
  }
  return { years: raw.years || [], g: raw.g || [], b: raw.b || [], byName, missing: false };
}

function namePoints(name) {
  const tracks = state.tracks;
  if (!tracks || tracks.missing) return null;
  const entry = tracks.byName.get(name);
  if (!entry) return [];
  const points = [];
  for (let i = 0; i < tracks.years.length; i++) {
    let count = 0;
    let present = false;
    if (state.sex !== "boys" && entry.g.has(i)) {
      count += entry.g.get(i);
      present = true;
    }
    if (state.sex !== "girls" && entry.b.has(i)) {
      count += entry.b.get(i);
      present = true;
    }
    if (!present) continue;
    const total = (state.sex === "boys" ? 0 : tracks.g[i] || 0) + (state.sex === "girls" ? 0 : tracks.b[i] || 0);
    if (!total) continue;
    points.push({
      year: tracks.years[i],
      index: i,
      count,
      total,
      share: Math.round((count * 1000) / total) / 10,
    });
  }
  return points;
}

function evolutionLine(points) {
  if (!points.length) return "This file does not print that name.";
  if (points.length === 1) return points[0].year + " is the only year this file prints the name.";
  const first = points[0];
  const last = points[points.length - 1];
  const delta = Math.round((last.share - first.share) * 10) / 10;
  return (
    first.year + " " + shareText(first.count, first.total) +
    " → " + last.year + " " + shareText(last.count, last.total) +
    " · " + formatShift(delta)
  );
}

function nameYears() {
  const tracks = state.tracks;
  if (tracks && Array.isArray(tracks.years) && tracks.years.length) return tracks.years;
  const view = rosterView();
  return view && view.year != null ? [view.year] : [];
}

function selectedNameYear() {
  const years = nameYears();
  if (!years.length) return null;
  if (state.nameYear == null || !years.includes(state.nameYear)) return years[years.length - 1];
  return state.nameYear;
}

function focusLine(country, row, view) {
  const year = selectedNameYear();
  const points = namePoints(row.name);
  if (points && year != null) {
    const point = points.find((item) => item.year === year);
    if (!point) return "Not in " + listPhrase(country) + " for " + year + ".";
    return placeLine(country, { count: point.count, cat: row.cat, origin: row.origin }, point.total, year);
  }
  return placeLine(country, row, view.total, view.year);
}

function renderNameYear() {
  const host = $("name-year");
  if (!host) return;
  const years = nameYears();
  if (years.length < 2) {
    host.replaceChildren();
    host.hidden = years.length === 0;
    delete host.dataset.years;
    if (years.length === 1) {
      const label = document.createElement("span");
      label.className = "kicker";
      label.textContent = "Year";
      const read = document.createElement("span");
      read.className = "year-read";
      read.textContent = String(years[0]);
      host.append(label, read);
      host.hidden = false;
    }
    return;
  }
  host.hidden = false;
  const key = years[0] + ":" + years[years.length - 1] + ":" + years.length;
  if (host.dataset.years !== key) {
    host.dataset.years = key;
    host.replaceChildren();
    const label = document.createElement("span");
    label.className = "kicker";
    label.textContent = "Year";
    const read = document.createElement("span");
    read.className = "year-read";
    const track = document.createElement("div");
    track.className = "year-range";
    const input = document.createElement("input");
    input.type = "range";
    input.min = "0";
    input.max = String(years.length - 1);
    input.step = "1";
    input.setAttribute("aria-label", "Year");
    const paintTrack = () => {
      const index = Math.max(0, years.indexOf(selectedNameYear()));
      const span = Math.max(1, years.length - 1);
      track.style.setProperty("--a", "0%");
      track.style.setProperty("--b", (index / span) * 100 + "%");
      input.value = String(index);
      read.textContent = String(years[index]);
    };
    const choose = (index) => {
      state.nameYear = years[index];
      paintTrack();
      paintNamesFoot();
      renderTop();
      refreshNamePanel();
      if ($("name-query").value.trim()) lookupName();
      if ($("name-compare-query") && $("name-compare-query").value.trim()) lookupCompare();
    };
    input.addEventListener("input", () => choose(Number(input.value)));
    track.addEventListener("pointerdown", (event) => {
      if (event.target !== track) return;
      const rect = track.getBoundingClientRect();
      const ratio = rect.width ? (event.clientX - rect.left) / rect.width : 0;
      choose(Math.round(Math.min(1, Math.max(0, ratio)) * (years.length - 1)));
    });
    track.append(input);
    host.append(label, read, track);
    host._paintYear = paintTrack;
  }
  if (typeof host._paintYear === "function") host._paintYear();
}

function refreshNamePanel() {
  const view = rosterView();
  if (!view || !state.country || !state.namePick) return;
  const still = view.rows.find((row) => row.name === state.namePick.name);
  if (!still) return;
  state.namePick = still;
  if (state.nameCompare) {
    const other = view.rows.find((row) => row.name === state.nameCompare.name);
    state.nameCompare = other && other.name !== still.name ? other : null;
  }
  paintResult($("name-result"), still.name, focusLine(state.country, still, view));
  paintCompare();
  paintEvolution($("name-evol"), still.name);
}

function hideCompare() {
  const look = $("name-compare-look");
  const host = $("name-compare");
  if (look) look.hidden = true;
  if (host) host.hidden = true;
  const query = $("name-compare-query");
  if (query) query.value = "";
  $("name-compare-result").replaceChildren();
  $("name-compare-evol").replaceChildren();
}

function showCompare() {
  const look = $("name-compare-look");
  if (look) look.hidden = !state.namePick;
}

function paintCompare() {
  showCompare();
  const host = $("name-compare");
  const result = $("name-compare-result");
  const evol = $("name-compare-evol");
  if (!result || !evol) return;
  result.replaceChildren();
  evol.replaceChildren();
  if (host) host.hidden = true;
  if (!state.namePick || !state.country) return;
  const view = rosterView();
  if (!view) return;
  if (!state.nameCompare) return;
  const year = selectedNameYear();
  const points = namePoints(state.nameCompare.name);
  const point = points && year != null ? points.find((item) => item.year === year) : null;
  const line = point
    ? shareText(point.count, point.total)
    : "Not in " + listPhrase(state.country) + " for " + year + ".";
  paintResult(result, state.nameCompare.name, line);
  if (points == null) evol.textContent = "The yearly counts did not load.";
  else evol.textContent = evolutionLine(points);
  if (host) host.hidden = false;
}

function findRosterNames(query) {
  const view = rosterView();
  if (!query || !view) return [];
  const folded = foldName(query);
  const found = view.rows.filter((row) => {
    if (foldName(row.name) === folded) return true;
    if (row.name.split("/").some((part) => foldName(part) === folded)) return true;
    return printedReadings(row.name).some((value) => value && foldName(value) === folded);
  });
  found.sort((a, b) => {
    const exactA = foldName(a.name) === folded ? 1 : 0;
    const exactB = foldName(b.name) === folded ? 1 : 0;
    if (exactA !== exactB) return exactB - exactA;
    return b.count - a.count || a.name.localeCompare(b.name);
  });
  return found;
}

function niceShareCeiling(maxShare) {
  for (const step of [0.5, 1, 2, 5, 10, 20, 50, 100]) {
    if (maxShare <= step) return step;
  }
  return 100;
}

function shareGrid(max) {
  if (max <= 0.5) return [0, 0.5];
  if (max <= 1) return [0, 0.5, 1];
  if (max <= 2) return [0, 1, 2];
  if (max <= 5) return [0, 1, 2, 3, 4, 5];
  if (max <= 10) return [0, 5, 10];
  if (max <= 20) return [0, 5, 10, 15, 20];
  if (max <= 50) return [0, 10, 20, 30, 40, 50];
  return [0, 20, 40, 60, 80, 100];
}

function gridLabel(value, max) {
  if (value === 0) return "0";
  if (max < 10) return (value % 1 === 0 ? String(value) : value.toFixed(1)) + "%";
  return String(value);
}

function nameYearTicks(count) {
  if (count <= 8) return Array.from({ length: count }, (_, index) => index);
  const last = count - 1;
  const ticks = new Set([0, last]);
  const step = Math.max(1, Math.round(last / 4));
  for (let index = step; index < last; index += step) ticks.add(index);
  const ordered = [...ticks].sort((a, b) => a - b);
  if (ordered.length >= 3 && last - ordered[ordered.length - 2] < 2) ordered.splice(ordered.length - 2, 1);
  return ordered;
}

function hideNameTip() {
  const tip = $("name-tip");
  if (tip) tip.hidden = true;
}

function nameSeries() {
  const series = [];
  if (state.namePick) {
    series.push({
      name: state.namePick.name,
      color: NAME_LINE,
      hover: "#f0d48a",
      points: namePoints(state.namePick.name),
    });
  }
  if (state.nameCompare && (!state.namePick || state.nameCompare.name !== state.namePick.name)) {
    series.push({
      name: state.nameCompare.name,
      color: NAME_LINE_B,
      hover: "#f0a0aa",
      points: namePoints(state.nameCompare.name),
    });
  }
  for (const item of series) {
    item.byIndex = new Map((item.points || []).map((point) => [point.index, point]));
  }
  return series;
}

function renderNameTip(year, index, event) {
  const tip = $("name-tip");
  if (!tip) return;
  tip.replaceChildren();
  const heading = document.createElement("p");
  heading.className = "tip-year";
  heading.textContent = String(year);
  tip.append(heading);
  const series = nameSeries();
  let total = 0;
  let any = false;
  for (const item of series) {
    const point = item.byIndex.get(index) || null;
    const row = document.createElement("div");
    row.className = "tip-row";
    const swatch = document.createElement("i");
    swatch.style.background = item.color;
    const label = document.createElement("span");
    label.textContent = displayName(item.name);
    const pct = document.createElement("b");
    pct.textContent = point ? shareText(point.count, point.total) : "—";
    row.append(swatch, label, pct);
    tip.append(row);
    if (point) {
      any = true;
      total = point.total;
      if (series.length > 1) {
        const births = document.createElement("p");
        births.className = "tip-births";
        births.textContent = formatInt(point.count) + " " + peopleWord(state.country);
        tip.append(births);
      }
    } else if (series.length > 1) {
      const missing = document.createElement("p");
      missing.className = "tip-births";
      missing.textContent = "Not printed in this file.";
      tip.append(missing);
    }
  }
  if (series.length === 1) {
    const point = series[0].byIndex.get(index) || null;
    const births = document.createElement("p");
    births.className = "tip-births";
    births.textContent = point
      ? formatInt(point.count) + " " + peopleWord(state.country) + " · of " + formatInt(point.total)
      : "Not printed in this file.";
    tip.append(births);
  } else if (any && total) {
    const births = document.createElement("p");
    births.className = "tip-births";
    births.textContent = "of " + formatInt(total);
    tip.append(births);
  }
  tip.hidden = false;
  placeTip(tip, event);
}

function paintEvolution(host, name) {
  host.replaceChildren();
  hideNameTip();
  if (!name) return;
  const points = namePoints(name);
  const line = document.createElement("p");
  if (points == null) line.textContent = "The yearly counts did not load.";
  else line.textContent = evolutionLine(points);
  host.append(line);
  const years = state.tracks && state.tracks.years;
  const series = nameSeries();
  const drawable = series.filter((item) => item.points && item.points.length >= 2);
  if (!drawable.length || !years || years.length < 2) return;
  const plot = document.createElement("div");
  plot.className = "name-plot";
  if (series.length > 1) {
    const legend = document.createElement("div");
    legend.className = "name-legend";
    for (const item of series) {
      const chip = document.createElement("span");
      chip.style.color = item.color;
      const mark = document.createElement("i");
      if (item.color === NAME_LINE_B) mark.style.borderTopStyle = "dashed";
      const label = document.createElement("span");
      label.textContent = displayName(item.name);
      chip.append(mark, label);
      legend.append(chip);
    }
    plot.append(legend);
  }
  const canvas = document.createElement("div");
  canvas.className = "name-canvas";
  plot.append(canvas);
  host.append(plot);
  const legend = plot.querySelector(".name-legend");
  if (legend) canvas.style.top = legend.offsetHeight + 4 + "px";
  const ns = "http://www.w3.org/2000/svg";
  const shares = drawable.flatMap((item) => item.points.map((point) => point.share));
  const ceiling = niceShareCeiling(Math.max(...shares, 0.1));

  function el(tag, attrs) {
    const node = document.createElementNS(ns, tag);
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    return node;
  }

  function draw() {
    const width = Math.max(240, Math.round(canvas.clientWidth || 760));
    const height = Math.max(96, Math.round(canvas.clientHeight || 180));
    const pad = { l: 44, r: 16, t: 14, b: 28 };
    const innerW = width - pad.l - pad.r;
    const innerH = height - pad.t - pad.b;
    const count = years.length;
    const xAt = (index) => pad.l + (count === 1 ? innerW / 2 : (index / (count - 1)) * innerW);
    const yAt = (share) => pad.t + (1 - Math.max(0, share) / ceiling) * innerH;
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", "0 0 " + width + " " + height);
    svg.setAttribute("preserveAspectRatio", "xMidYMid meet");
    svg.setAttribute("role", "img");
    const names = series.map((item) => displayName(item.name)).join(" and ");
    svg.setAttribute("aria-label", names + " from " + years[0] + " to " + years[years.length - 1]);
    svg.append(el("rect", { x: "0", y: "0", width: String(width), height: String(height), fill: "transparent" }));
    for (const mark of shareGrid(ceiling)) {
      const y = yAt(mark);
      svg.append(el("line", {
        x1: pad.l, x2: width - pad.r, y1: y, y2: y,
        stroke: "#d4af5a", "stroke-opacity": mark === 0 ? "0.55" : "0.22", "stroke-width": "1",
        "stroke-dasharray": mark === 0 ? "none" : "2 5",
      }));
      const label = el("text", {
        x: pad.l - 8, y: y + 4, "text-anchor": "end",
        "font-size": "12", "font-family": "ui-monospace, monospace", fill: "#a89b88",
      });
      label.textContent = gridLabel(mark, ceiling);
      svg.append(label);
    }
    series.forEach((item, seriesIndex) => {
      if (!item.points || !item.points.length) return;
      let path = "";
      let previous = null;
      for (const point of item.points) {
        const command = !previous || point.index - previous.index > 1 ? "M" : "L";
        path += command + xAt(point.index).toFixed(1) + " " + yAt(point.share).toFixed(1);
        previous = point;
      }
      svg.append(el("path", {
        d: path, fill: "none", stroke: item.color, "stroke-width": "2.4",
        "stroke-linejoin": "round", "stroke-linecap": "round",
        "stroke-dasharray": seriesIndex === 1 ? "7 4" : "none",
      }));
      for (const point of item.points) {
        const alone = !item.byIndex.has(point.index - 1) && !item.byIndex.has(point.index + 1);
        if (!alone) continue;
        svg.append(el("circle", {
          class: "name-alone-dot",
          cx: xAt(point.index).toFixed(1), cy: yAt(point.share).toFixed(1), r: "3.5",
          fill: item.color, stroke: "#0c100e", "stroke-width": "1.2",
        }));
      }
    });
    const selected = Math.max(0, years.indexOf(selectedNameYear()));
    series.forEach((item) => {
      const hit = item.byIndex.get(selected);
      if (!hit) return;
      svg.append(el("circle", {
        class: "name-selected-dot",
        cx: xAt(selected).toFixed(1), cy: yAt(hit.share).toFixed(1), r: "4.5",
        fill: item.color, stroke: "#0c100e", "stroke-width": "1.5",
      }));
    });
    series.forEach((item, seriesIndex) => {
      svg.append(el("circle", {
        class: "name-hover-dot",
        "data-series": String(seriesIndex),
        cx: "0", cy: "0", r: "4.5",
        fill: item.hover, stroke: "#0c100e", "stroke-width": "1.5", opacity: "0",
      }));
    });
    svg.append(el("line", {
      class: "name-cursor",
      x1: xAt(selected), x2: xAt(selected), y1: pad.t, y2: pad.t + innerH,
      stroke: "#ebe4d6", "stroke-width": "1", "stroke-dasharray": "3 4", "stroke-opacity": "0.85",
    }));
    for (const index of nameYearTicks(count)) {
      const label = el("text", {
        x: xAt(index), y: height - 8,
        "text-anchor": index === 0 ? "start" : index === count - 1 ? "end" : "middle",
        "font-size": "13", "font-family": "ui-monospace, monospace", fill: "#c8bfae",
      });
      label.textContent = String(years[index]);
      svg.append(label);
    }
    svg.dataset.padLeft = String(pad.l);
    svg.dataset.padTop = String(pad.t);
    svg.dataset.innerW = String(innerW);
    svg.dataset.innerH = String(innerH);
    svg.dataset.ceiling = String(ceiling);
    svg.dataset.count = String(count);
    canvas.replaceChildren(svg);
  }

  function indexFromEvent(event) {
    const svg = canvas.querySelector("svg");
    if (!svg || !svg.getScreenCTM()) return 0;
    const point = svg.createSVGPoint();
    point.x = event.clientX;
    point.y = event.clientY;
    const local = point.matrixTransform(svg.getScreenCTM().inverse());
    const count = Number(svg.dataset.count);
    if (count <= 1) return 0;
    const ratio = (local.x - Number(svg.dataset.padLeft)) / Number(svg.dataset.innerW);
    return Math.max(0, Math.min(count - 1, Math.round(ratio * (count - 1))));
  }

  function moveCursor(index) {
    const svg = canvas.querySelector("svg");
    if (!svg) return;
    const count = Number(svg.dataset.count);
    const padLeft = Number(svg.dataset.padLeft);
    const padTop = Number(svg.dataset.padTop);
    const innerW = Number(svg.dataset.innerW);
    const innerH = Number(svg.dataset.innerH);
    const x = padLeft + (count === 1 ? innerW / 2 : (index / (count - 1)) * innerW);
    const cursor = svg.querySelector(".name-cursor");
    if (cursor) {
      cursor.setAttribute("x1", x);
      cursor.setAttribute("x2", x);
      cursor.setAttribute("y1", padTop);
      cursor.setAttribute("y2", padTop + innerH);
    }
    const selected = years.indexOf(selectedNameYear());
    series.forEach((item, seriesIndex) => {
      const dot = svg.querySelector('.name-hover-dot[data-series="' + seriesIndex + '"]');
      if (!dot) return;
      const point = item.byIndex.get(index);
      if (!point || index === selected) {
        dot.setAttribute("opacity", "0");
        return;
      }
      const y = padTop + (1 - point.share / ceiling) * innerH;
      dot.setAttribute("opacity", "1");
      dot.setAttribute("cx", x.toFixed(1));
      dot.setAttribute("cy", y.toFixed(1));
    });
  }

  let nameFrame = 0;
  let namePending = null;
  let nameShown = null;
  canvas.addEventListener("pointermove", (event) => {
    namePending = event;
    if (nameFrame) return;
    nameFrame = requestAnimationFrame(() => {
      nameFrame = 0;
      const current = namePending;
      namePending = null;
      if (!current) return;
      const index = indexFromEvent(current);
      moveCursor(index);
      const year = years[index];
      const tip = $("name-tip");
      if (nameShown === year && tip && !tip.hidden) placeTip(tip, current);
      else {
        renderNameTip(year, index, current);
        nameShown = year;
      }
    });
  });
  canvas.addEventListener("pointerleave", () => {
    namePending = null;
    if (nameFrame) cancelAnimationFrame(nameFrame);
    nameFrame = 0;
    nameShown = null;
    hideNameTip();
    const selected = Math.max(0, years.indexOf(selectedNameYear()));
    moveCursor(selected);
  });
  canvas.addEventListener("click", (event) => {
    const index = indexFromEvent(event);
    state.nameYear = years[index];
    renderNameYear();
    refreshNamePanel();
  });
  draw();
  if (typeof ResizeObserver !== "undefined") {
    const observer = new ResizeObserver(() => {
      if (legend) canvas.style.top = legend.offsetHeight + 4 + "px";
      const key = canvas.clientWidth + "x" + canvas.clientHeight;
      if (canvas.clientWidth < 40 || canvas.clientHeight < 40 || key === canvas.dataset.drawn) return;
      canvas.dataset.drawn = key;
      draw();
    });
    observer.observe(canvas);
    observer.observe(plot);
  }
}

function renderTop() {
  const host = $("name-top");
  host.replaceChildren();
  const view = yearView();
  if (!view) return;
  const shown = [...view.rows].sort((a, b) => b.count - a.count || a.name.localeCompare(b.name)).slice(0, 10);
  const kicker = document.createElement("p");
  kicker.className = "kicker";
  kicker.textContent = "Top " + shown.length + " · " + view.year;
  const list = document.createElement("div");
  list.className = "name-rows";
  list.setAttribute("role", "group");
  list.setAttribute("aria-label", "Top " + shown.length + " in " + view.year);
  shown.forEach((row, index) => {
    const line = document.createElement("div");
    line.className = "name-line";
    const button = document.createElement("button");
    button.type = "button";
    button.className = "name-row";
    const primary = state.namePick && state.namePick.name === row.name;
    const compared = state.nameCompare && state.nameCompare.name === row.name;
    button.setAttribute("aria-pressed", primary || compared ? "true" : "false");
    if (compared && !primary) button.dataset.compare = "true";
    const place = document.createElement("span");
    place.className = "place";
    place.textContent = String(index + 1);
    const who = document.createElement("span");
    who.textContent = displayName(row.name);
    const pct = document.createElement("span");
    pct.className = "pct";
    pct.textContent = shareText(row.count, view.total);
    button.append(place, who, pct);
    button.addEventListener("click", () => {
      const compareField = $("name-compare-query");
      if (state.namePick && compareField && document.activeElement === compareField && row.name !== state.namePick.name) {
        compareField.value = displayName(row.name);
        lookupCompare();
        return;
      }
      selectName(row, view);
    });
    line.append(button);
    if (state.iso && canFavourite(row.name)) line.append(favButton(state.iso, row.name));
    list.append(line);
  });
  host.append(kicker, list);
}

function selectName(row, view, source) {
  const current = view || yearView();
  if (!current || !state.country) return;
  if (source !== "lookup") $("name-query").value = "";
  state.namePick = row;
  if (state.nameCompare && state.nameCompare.name === row.name) {
    state.nameCompare = null;
    if ($("name-compare-query")) $("name-compare-query").value = "";
  }
  paintResult($("name-result"), row.name, focusLine(state.country, row, current));
  paintCompare();
  paintEvolution($("name-evol"), row.name);
  renderTop();
  renderFavourites();
}

function fillStock(view) {
  const select = $("name-stock");
  const origins = new Set();
  for (const row of view.rows) {
    if (row.cat === "foreign" && row.origin) origins.add(row.origin);
  }
  const previous = state.nameStock || "local";
  select.replaceChildren();
  const local = document.createElement("optgroup");
  local.label = "In this file";
  for (const [value, label] of [
    ["local", "Local stock"],
    ["traditional", "Traditional"],
    ["modern", "Modern"],
    ["regional", "Regional"],
  ]) {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = label;
    local.append(option);
  }
  select.append(local);
  const sorted = [...origins].sort((a, b) => a.localeCompare(b));
  if (sorted.length) {
    const group = document.createElement("optgroup");
    group.label = "A listed origin";
    for (const origin of sorted) {
      const option = document.createElement("option");
      option.value = "origin:" + origin;
      option.textContent = origin;
      group.append(option);
    }
    select.append(group);
  }
  const allowed = new Set(["local", "traditional", "modern", "regional", ...sorted.map((origin) => "origin:" + origin)]);
  state.nameStock = allowed.has(previous) ? previous : "local";
  select.value = state.nameStock;
}

function suggestName() {
  const view = yearView();
  const host = $("name-result");
  if (!view || !state.country) return;
  const band = state.nameBand || "common";
  let pool = view.rows.filter((row) => inStock(row, state.nameStock) && inBand(row.count, view.total, band));
  if (state.namePick && pool.length > 1) {
    const other = pool.filter((row) => row.name !== state.namePick.name);
    if (other.length) pool = other;
  }
  if (!pool.length) {
    state.namePick = null;
    state.nameCompare = null;
    paintResult(host, "", "No name in this file sits in that band.");
    $("name-evol").replaceChildren();
    hideCompare();
    renderTop();
    return;
  }
  let total = 0;
  for (const row of pool) total += row.count;
  let ticket = Math.random() * total;
  let pick = pool[pool.length - 1];
  for (const row of pool) {
    ticket -= row.count;
    if (ticket <= 0) {
      pick = row;
      break;
    }
  }
  selectName(pick, view);
}

function lookupName() {
  const query = $("name-query").value.trim();
  const view = rosterView();
  const shown = yearView();
  if (!query || !view || !shown || !state.country) return;
  const found = findRosterNames(query);
  if (!found.length) {
    state.namePick = null;
    state.nameCompare = null;
    paintResult($("name-result"), "", query + " is not in " + listPhrase(state.country) + " for " + view.year + ".");
    $("name-evol").replaceChildren();
    hideCompare();
    renderTop();
    renderFavourites();
    return;
  }
  selectName(found[0], shown, "lookup");
}

function lookupCompare() {
  const input = $("name-compare-query");
  const result = $("name-compare-result");
  const evol = $("name-compare-evol");
  if (!input || !result || !evol) return;
  const query = input.value.trim();
  const view = rosterView();
  if (!state.namePick || !view || !state.country) {
    state.nameCompare = null;
    result.replaceChildren();
    evol.replaceChildren();
    return;
  }
  if (!query) {
    state.nameCompare = null;
    result.replaceChildren();
    evol.replaceChildren();
    paintEvolution($("name-evol"), state.namePick.name);
    renderTop();
    renderFavourites();
    return;
  }
  const found = findRosterNames(query);
  if (!found.length) {
    state.nameCompare = null;
    paintResult(result, "", query + " is not in " + listPhrase(state.country) + " for " + view.year + ".");
    evol.replaceChildren();
    $("name-compare").hidden = false;
    paintEvolution($("name-evol"), state.namePick.name);
    renderTop();
    renderFavourites();
    return;
  }
  if (found[0].name === state.namePick.name) {
    state.nameCompare = null;
    paintResult(result, "", "Same name.");
    evol.replaceChildren();
    $("name-compare").hidden = false;
    paintEvolution($("name-evol"), state.namePick.name);
    renderTop();
    renderFavourites();
    return;
  }
  state.nameCompare = found[0];
  paintCompare();
  paintEvolution($("name-evol"), state.namePick.name);
  renderTop();
  renderFavourites();
}

function paintNamesFoot() {
  const country = state.country;
  if (!country) return;
  let text = "The percentage is a share of " + listPhrase(country) + ", for the sex selected. The change runs from the first year that prints the name to the last. A year that leaves it out is not counted as zero. A top or a floor is not every birth. Local stock is traditional, modern, and regional. An origin is a reading of the spelling.";
  if (state.favourites.length) {
    text += " Close keeps the sex of the favourite. It ranks names of the same style, and may add one or two similar spellings still in use.";
  }
  const latest = rosterView();
  const year = selectedNameYear();
  if (latest && year != null && year !== latest.year) {
    text += " The list is that year's top among names still printed in " + latest.year + ".";
  }
  $("names-foot").textContent = text;
}

async function ensureRoster() {
  const iso = state.iso;
  if (state.roster && state.rosterIso === iso) return state.roster;
  state.roster = null;
  state.rosterIso = iso;
  try {
    state.roster = await loadJson("data/rosters/" + iso.toLowerCase() + ".json");
  } catch (error) {
    state.roster = { year: null, names: [] };
  }
  if (state.rosterIso !== iso) return null;
  return state.roster;
}

async function ensureTracks() {
  const iso = state.iso;
  if (state.tracks && state.tracksIso === iso) return state.tracks;
  state.tracks = null;
  state.tracksIso = iso;
  try {
    state.tracks = indexTracks(await loadJson("data/tracks/" + iso.toLowerCase() + ".json"));
  } catch (error) {
    state.tracks = { years: [], g: [], b: [], byName: new Map(), missing: true };
  }
  if (state.tracksIso !== iso) return null;
  return state.tracks;
}

async function renderNames() {
  const country = state.country;
  const iso = state.iso;
  if (!country || state.view !== "names") return;
  $("names-name").textContent = country.name;
  renderScope();
  const across = state.nameScope === "across";
  $("names-across").hidden = !across;
  if (across) {
    $("names-controls").hidden = true;
    $("name-or").hidden = true;
    $("name-year").hidden = true;
    $("names-note").hidden = true;
    $("names-note").textContent = "";
    $("names-foot").textContent = "";
    $("name-top").replaceChildren();
    $("name-result").replaceChildren();
    $("name-evol").replaceChildren();
    hideCompare();
    hideNameTip();
    renderSex();
    renderScript();
    renderFavourites();
    await renderAcross();
    renderFavourites();
    return;
  }
  const roster = await ensureRoster();
  await ensureTracks();
  if (!roster || state.iso !== iso || state.view !== "names") return;
  const ready = Array.isArray(roster.names) && roster.names.length > 0;
  $("names-controls").hidden = !ready;
  $("name-or").hidden = !ready;
  $("name-band").value = state.nameBand || "common";
  if (!ready) {
    $("names-note").hidden = false;
    $("names-note").textContent = "This register has no name list on the page.";
    $("name-year").hidden = true;
    $("names-foot").textContent = "";
    $("name-top").replaceChildren();
    $("name-result").replaceChildren();
    $("name-evol").replaceChildren();
    hideCompare();
    renderFavourites();
    return;
  }
  const view = rosterView();
  fillStock(view);
  $("names-note").hidden = true;
  $("names-note").textContent = "";
  renderNameYear();
  paintNamesFoot();
  renderSex();
  renderScript();
  if (state.pendingOpen && state.pendingOpen.iso === iso) {
    applyPendingOpen();
  } else if (state.namePick) {
    const still = view.rows.find((row) => row.name === state.namePick.name);
    if (still) {
      state.namePick = still;
      if (state.nameCompare) {
        const other = view.rows.find((row) => row.name === state.nameCompare.name);
        state.nameCompare = other && other.name !== still.name ? other : null;
      }
      paintResult($("name-result"), still.name, focusLine(country, still, view));
      paintCompare();
      paintEvolution($("name-evol"), still.name);
    } else {
      state.namePick = null;
      state.nameCompare = null;
      $("name-result").replaceChildren();
      $("name-evol").replaceChildren();
      hideCompare();
    }
  } else {
    $("name-evol").replaceChildren();
    hideCompare();
  }
  renderTop();
  renderFavourites();
  if ($("name-query").value.trim()) lookupName();
  if (state.namePick && $("name-compare-query") && $("name-compare-query").value.trim()) lookupCompare();
  renderFavourites();
}

function listedCountry(iso) {
  return (state.index && state.index.countries || []).find((country) => country.iso2 === iso) || null;
}

function acrossSexNote() {
  const chosen = selectedAcross();
  if (chosen.some((iso) => iso === "BR" || iso === "AR")) {
    return "Brazil and Argentina do not publish sex. Girls and Boys are read from the spelling.";
  }
  return "";
}

function selectedAcross() {
  const known = new Set((state.index && state.index.countries || []).map((country) => country.iso2));
  const chosen = [];
  for (const iso of state.acrossIsos) {
    if (known.has(iso) && !chosen.includes(iso)) chosen.push(iso);
  }
  return chosen;
}

function ensureAcrossSeed() {
  if (!state.iso) return;
  if (!state.acrossIsos.includes(state.iso)) state.acrossIsos = [state.iso, ...state.acrossIsos];
}

function coveragePhrase(country) {
  if (!country) return "the published list";
  if (country.coverage) return "the published " + country.coverage;
  return "the published list";
}

function yearSpan(first, last) {
  if (first == null || last == null) return "";
  return first === last ? String(first) : first + "–" + last;
}

function absentAcrossLine(country, year, from) {
  const place = country ? country.name : "this register";
  const when = from != null && year != null && from !== year
    ? " from " + from + " to " + year
    : year != null ? " for " + year : "";
  if (country && country.coverage && String(country.coverage).startsWith("top ")) {
    return "Not in " + place + "’s published " + country.coverage + when + ". A name outside that list is absent, not zero.";
  }
  if (country && country.coverage) {
    return "Not in " + place + "’s published list marked " + country.coverage + when + ". A name under that floor is absent, not zero.";
  }
  return place + " does not print that name in " + coveragePhrase(country) + when + ".";
}

function peopleWordFor(iso) {
  if (iso === "AR") return state.sex === "girls" ? "girls" : state.sex === "boys" ? "boys" : "given names";
  if (iso === "EC") return state.sex === "girls" ? "girls" : state.sex === "boys" ? "boys" : "inscriptions";
  if (state.sex === "girls") return "girls";
  if (state.sex === "boys") return "boys";
  return "children";
}

function closeKey(text) {
  return foldName(text).replaceAll("C", "K");
}

function kunreiKey(text) {
  return closeKey(text)
    .replaceAll("SHA", "SYA")
    .replaceAll("SHU", "SYU")
    .replaceAll("SHO", "SYO")
    .replaceAll("CHA", "TYA")
    .replaceAll("CHU", "TYU")
    .replaceAll("CHO", "TYO")
    .replaceAll("JA", "ZYA")
    .replaceAll("JU", "ZYU")
    .replaceAll("JO", "ZYO")
    .replaceAll("SHI", "SI")
    .replaceAll("CHI", "TI")
    .replaceAll("TSU", "TU")
    .replaceAll("FU", "HU")
    .replaceAll("JI", "ZI");
}

function soundKeys(text, japan) {
  const keys = new Set();
  const plain = closeKey(text);
  if (!plain) return keys;
  keys.add(plain);
  if (!japan) return keys;
  const kunrei = kunreiKey(text);
  keys.add(kunrei);
  keys.add(plain.replaceAll("L", "R"));
  keys.add(kunrei.replaceAll("L", "R"));
  return keys;
}

function latinLabel(text) {
  return /^[\p{Script=Latin}\p{M}\s'.-]+$/u.test(String(text || ""));
}

function matchKeys(iso, name, japan, sex) {
  const keys = new Set();
  for (const key of soundKeys(name, japan)) keys.add(key);
  for (const reading of readingFor(iso, name, sex)) {
    for (const key of soundKeys(reading, japan)) keys.add(key);
  }
  return keys;
}

function groupKeys(iso, name, japan, sex) {
  const readings = readingFor(iso, name, sex);
  const keys = new Set();
  if (!readings.length) {
    for (const key of soundKeys(name, japan)) keys.add(key);
    return keys;
  }
  for (const reading of readings) {
    for (const key of soundKeys(reading, japan)) keys.add(key);
  }
  return keys;
}

function historyTotal(roster, year, sex) {
  if (!roster || !Array.isArray(roster.years)) return 0;
  const index = roster.years.indexOf(year);
  if (index < 0) return 0;
  const girls = Number(roster.g && roster.g[index]) || 0;
  const boys = Number(roster.b && roster.b[index]) || 0;
  if (sex === "g") return girls;
  if (sex === "b") return boys;
  return girls + boys;
}

function indexAcrossRoster(roster, iso, japan, sex) {
  const want = sex || null;
  const byFold = new Map();
  const byKey = new Map();
  const latest = roster.year;
  let total = roster.history ? historyTotal(roster, latest, want) : 0;
  for (const row of roster.names || []) {
    const name = row[0];
    const count = row[1];
    const sexCode = row[2];
    const first = roster.history ? row[3] : latest;
    const last = roster.history ? row[4] : latest;
    if (want && sexCode !== want) continue;
    if (!name || count <= 0) continue;
    if (!roster.history) total += count;
    if (String(name).trim().toUpperCase() === "NOMBRE UNICO") continue;
    const keys = groupKeys(iso, name, japan, want);
    for (const key of keys) {
      let entry = byFold.get(key);
      if (!entry) {
        entry = { key, spellings: [], names: [], readings: [], parts: [], count: 0, first, last, total: 0 };
        byFold.set(key, entry);
      }
      entry.first = Math.min(entry.first, first);
      if (last > entry.last) {
        entry.last = last;
        entry.count = 0;
        entry.total = 0;
      }
      if (last === entry.last) {
        entry.count += count;
        entry.total = roster.history ? historyTotal(roster, last, want) : total;
      }
      if (!entry.names.includes(name)) entry.names.push(name);
      const printed = displayName(name, true);
      if (!entry.spellings.includes(printed)) entry.spellings.push(printed);
      const readings = readingFor(iso, name, want);
      if (!entry.parts.some((part) => part.name === name)) {
        entry.parts.push({ name, printed, count, first, last, readings });
      }
      for (const reading of readings) {
        if (!entry.readings.includes(reading)) entry.readings.push(reading);
      }
      for (const match of matchKeys(iso, name, japan, want)) {
        if (!byKey.has(match)) byKey.set(match, entry);
      }
    }
  }
  if (!roster.history) {
    for (const entry of byFold.values()) entry.total = total;
  }
  return { year: latest, from: roster.from || latest, total, byFold, byKey };
}

function readingFor(iso, name, sex) {
  const readings = state.acrossReadings[iso];
  if (!readings) return [];
  if (readings.names) {
    const value = readings.names[name];
    if (!value) return [];
    return Array.isArray(value) ? value.filter(Boolean) : [value];
  }
  const tables = sex === "g" ? [readings.g] : sex === "b" ? [readings.b] : [readings.all, readings.g, readings.b];
  const found = [];
  for (const table of tables) {
    const value = table && table[name];
    const list = Array.isArray(value) ? value : value ? [value] : [];
    for (const reading of list) {
      if (reading && !found.includes(reading)) found.push(reading);
    }
  }
  return found;
}

function findAcrossEntry(view, query) {
  const folded = foldName(query);
  if (!folded) return null;
  const japan = selectedAcross().includes("JP");
  for (const key of soundKeys(query, japan)) {
    if (view.byKey && view.byKey.has(key)) return view.byKey.get(key);
    if (view.byFold.has(key)) return view.byFold.get(key);
  }
  const closed = closeKey(query);
  for (const entry of view.byFold.values()) {
    if (entry.spellings.some((spelling) => foldName(spelling) === folded || closeKey(spelling) === closed)) return entry;
    if (entry.names.some((name) => String(name).split("/").some((part) => foldName(part) === folded))) return entry;
    if ((entry.readings || []).some((reading) => foldName(reading) === folded || closeKey(reading) === closed)) return entry;
  }
  return null;
}

function acrossSexPasses() {
  if (state.sex === "girls") return ["g"];
  if (state.sex === "boys") return ["b"];
  return ["g", "b"];
}

function acrossViews(sex) {
  const views = [];
  const japan = selectedAcross().includes("JP");
  for (const iso of selectedAcross()) {
    const roster = state.acrossRosters[iso];
    const country = listedCountry(iso);
    if (!roster || !country) continue;
    views.push({ iso, country, sex, ...indexAcrossRoster(roster, iso, japan, sex) });
  }
  return views;
}

function representativeLabel(parts) {
  const votes = new Map();
  function vote(label, iso) {
    if (!latinLabel(label)) return;
    const key = foldName(label);
    if (!key) return;
    let entry = votes.get(key);
    if (!entry) {
      entry = { label: displayName(label, true), countries: new Set() };
      votes.set(key, entry);
    }
    entry.countries.add(iso);
  }
  for (const part of parts) {
    for (const spelling of part.hit.spellings || []) vote(spelling, part.view.iso);
    for (const reading of part.hit.readings || []) vote(reading, part.view.iso);
  }
  const ranked = [...votes.values()].sort((a, b) => b.countries.size - a.countries.size || a.label.localeCompare(b.label));
  if (ranked.length) return ranked[0].label;
  return (parts[0] && parts[0].hit.spellings[0]) || "";
}

function countryFit(hit, view) {
  const denom = hit.total || view.total || 0;
  const share = denom ? hit.count / denom : 0;
  const span = Math.max(1, (view.year || 0) - (view.from || view.year || 0));
  const age = Math.max(0, (view.year || 0) - (hit.last || 0));
  const recency = Math.max(0, 1 - age / span);
  const common = Math.min(1, Math.log1p(share * 100) / Math.log1p(5));
  return 0.65 * common + 0.35 * recency;
}

function compatibilityScore(parts, chosen) {
  if (!parts.length || !chosen) return 0;
  const fit = parts.reduce((sum, part) => sum + countryFit(part.hit, part.view), 0) / parts.length;
  return Math.round(100 * (parts.length / chosen) * fit);
}

function countryScore(hit, view) {
  return Math.round(100 * countryFit(hit, view));
}

function scoreText(score) {
  return score + "%";
}

function countryScores(parts, views) {
  const found = new Map(parts.map((part) => [part.view.iso, part]));
  return views.map((view) => {
    const part = found.get(view.iso);
    return {
      name: view.country.name,
      score: part ? countryScore(part.hit, part.view) : null,
    };
  });
}

function acrossIntersection(views) {
  if (views.length < 2) return [];
  const keys = new Set();
  for (const view of views) {
    for (const key of view.byFold.keys()) keys.add(key);
  }
  const rows = [];
  const seen = new Set();
  for (const key of keys) {
    const parts = [];
    for (const view of views) {
      const hit = view.byFold.get(key);
      if (!hit || !hit.names.length) continue;
      const denom = hit.total || view.total;
      const share = denom ? (hit.count * 100) / denom : 0;
      parts.push({ view, hit, share });
    }
    if (parts.length < 2) continue;
    const signature = parts.map((part) => part.view.iso + ":" + part.hit.names.join("/")).join("|");
    if (seen.has(signature)) continue;
    seen.add(signature);
    const score = compatibilityScore(parts, views.length);
    rows.push({
      key,
      label: representativeLabel(parts) || key,
      parts,
      score,
      countryScores: countryScores(parts, views),
      complete: parts.length === views.length,
    });
  }
  const best = new Map();
  for (const row of rows) {
    const previous = best.get(row.label);
    if (!previous || row.parts.length > previous.parts.length || (row.parts.length === previous.parts.length && row.score > previous.score)) {
      best.set(row.label, row);
    }
  }
  const kept = [...best.values()].filter((row) => row.parts.length >= Math.max(2, views.length - 1));
  kept.sort((a, b) => Number(b.complete) - Number(a.complete) || b.score - a.score || a.label.localeCompare(b.label));
  return kept;
}

function acrossRankedRows() {
  const rows = [];
  for (const sex of acrossSexPasses()) {
    const views = acrossViews(sex);
    if (views.length < 2) continue;
    for (const row of acrossIntersection(views)) {
      row.sex = sex;
      row.pick = sex + ":" + row.key;
      rows.push(row);
    }
  }
  rows.sort((a, b) => Number(b.complete) - Number(a.complete) || b.score - a.score || a.label.localeCompare(b.label) || a.sex.localeCompare(b.sex));
  return rows;
}

function spellingLine(entry) {
  const bits = [...entry.spellings];
  for (const reading of entry.readings || []) {
    if (!bits.includes(reading)) bits.push(reading);
  }
  return bits.join(" · ");
}

function supportLine(part) {
  const country = part.view.country;
  const who = part.view.sex === "g" ? "girls" : part.view.sex === "b" ? "boys" : peopleWordFor(part.view.iso);
  const mark = country.coverage ? " · " + country.coverage : "";
  const span = yearSpan(part.hit.first, part.hit.last);
  const current = part.hit.last === part.view.year;
  const denom = part.hit.total || part.view.total;
  const lines = (part.hit.parts || []).map((item) => {
    const reading = (item.readings || []).filter((value) => value && value !== item.printed);
    const label = reading.length ? item.printed + " · " + reading.join(" · ") : item.printed;
    const years = yearSpan(item.first, item.last);
    if (item.last === part.view.year) {
      return label + " · " + years + " · " + shareText(item.count, part.view.total) + " of " + coveragePhrase(country) + " · " + formatInt(item.count) + " " + who;
    }
    return label + " · " + years + " · " + formatInt(item.count) + " " + who + " in " + item.last;
  });
  if (!lines.length) {
    const share = current
      ? shareText(part.hit.count, denom) + " of " + coveragePhrase(country) + " · "
      : "";
    lines.push(spellingLine(part.hit) + " · " + span + " · " + share + formatInt(part.hit.count) + " " + who);
  }
  return country.name + mark + " · " + span + " · " + lines.join(" · ");
}

function renderScope() {
  const host = $("names-scope");
  if (!host) return;
  host.replaceChildren();
  for (const [value, label] of [["one", "This country"], ["across", "Across countries"]]) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label;
    button.setAttribute("aria-pressed", state.nameScope === value ? "true" : "false");
    button.addEventListener("click", () => {
      if (state.nameScope === value) return;
      state.nameScope = value;
      if (value === "across") ensureAcrossSeed();
      renderSex();
      renderScript();
      renderNames();
    });
    host.append(button);
  }
}

function renderAcrossCountries() {
  const chosenHost = $("across-chosen");
  const add = $("across-add");
  if (!chosenHost || !add) return;
  chosenHost.replaceChildren();
  const chosen = selectedAcross();
  for (const iso of chosen) {
    const country = listedCountry(iso);
    if (!country) continue;
    const button = document.createElement("button");
    button.type = "button";
    button.className = "country";
    button.setAttribute("aria-pressed", "true");
    button.textContent = country.name;
    button.title = "Remove " + country.name;
    button.addEventListener("click", () => {
      state.acrossIsos = selectedAcross().filter((item) => item !== iso);
      state.acrossPick = null;
      renderAcross();
    });
    chosenHost.append(button);
  }
  const previous = add.value;
  add.replaceChildren();
  const placeholder = document.createElement("option");
  placeholder.value = "";
  placeholder.textContent = chosen.length ? "Add a country" : "Choose a country";
  add.append(placeholder);
  for (const country of state.index.countries || []) {
    if (chosen.includes(country.iso2)) continue;
    const option = document.createElement("option");
    option.value = country.iso2;
    option.textContent = country.coverage ? country.name + " · " + country.coverage : country.name;
    add.append(option);
  }
  add.value = [...add.options].some((option) => option.value === previous) ? previous : "";
}

function paintAcrossLookup(views, query, sex) {
  const host = $("across-lookup");
  if (!sex) host.replaceChildren();
  if (!query || views.length < 2) return;
  const title = document.createElement("p");
  title.className = "across-lookup-title";
  const strong = document.createElement("strong");
  strong.textContent = state.sex === "all" && sex ? query + " · " + (sex === "g" ? "girls" : "boys") : query;
  title.append(strong);
  const hits = [];
  for (const view of views) {
    const entry = findAcrossEntry(view, query);
    if (entry) hits.push({ view, hit: entry, share: 0 });
  }
  const score = document.createElement("span");
  score.className = "across-score";
  score.textContent = " " + scoreText(compatibilityScore(hits, views.length));
  title.append(score);
  const lookupHits = [];
  for (const view of views) {
    const entry = findAcrossEntry(view, query);
    if (!entry) continue;
    const name = acrossPrintedName({ hit: entry }, query);
    if (name) lookupHits.push({ iso: view.iso, name });
  }
  if (lookupHits.length) {
    const on = lookupHits.every((item) => isFavourite(item.iso, item.name));
    const star = document.createElement("button");
    star.type = "button";
    star.className = "fav-btn";
    star.setAttribute("aria-pressed", on ? "true" : "false");
    star.setAttribute("aria-label", (on ? "Remove " : "Save ") + query + " as a favourite");
    star.textContent = on ? "★" : "☆";
    star.addEventListener("click", (event) => {
      event.preventDefault();
      event.stopPropagation();
      for (const item of lookupHits) setFavourite(item.iso, item.name, !on);
      saveFavourites();
      refreshFavouriteMarks();
    });
    title.append(star);
  }
  host.append(title);
  const countryLine = document.createElement("p");
  countryLine.className = "across-meta";
  countryLine.textContent = views.map((view) => {
    const hit = hits.find((item) => item.view.iso === view.iso);
    return view.country.name + " " + (hit ? scoreText(countryScore(hit.hit, hit.view)) : "absent");
  }).join(" · ");
  host.append(countryLine);
  let foundAll = true;
  for (const view of views) {
    const entry = findAcrossEntry(view, query);
    if (entry) {
      const head = document.createElement("p");
      const mark = view.country.coverage ? " · " + view.country.coverage : "";
      head.textContent = view.country.name + mark + " · " + yearSpan(entry.first, entry.last);
      host.append(head);
      for (const item of entry.parts || []) {
        const line = document.createElement("p");
        const queryKeys = soundKeys(query, selectedAcross().includes("JP"));
        const reading = (item.readings || []).filter((value) => value && value !== item.printed && [...soundKeys(value, selectedAcross().includes("JP"))].some((key) => queryKeys.has(key)));
        const label = reading.length ? item.printed + " · " + reading.join(" · ") : item.printed;
        const years = yearSpan(item.first, item.last);
        const who = view.sex === "g" ? "girls" : view.sex === "b" ? "boys" : peopleWordFor(view.iso);
        if (item.last === view.year) {
          line.textContent = label + " · " + years + " · " + shareText(item.count, view.total) + " · " + formatInt(item.count) + " " + who;
        } else {
          line.textContent = label + " · " + years + " · " + formatInt(item.count) + " " + who + " in " + item.last;
        }
        host.append(line);
      }
    } else {
      foundAll = false;
      const line = document.createElement("p");
      line.textContent = view.country.name + " · " + yearSpan(view.from, view.year) + " · " + absentAcrossLine(view.country, view.year, view.from);
      host.append(line);
    }
  }
  if (!foundAll) {
    const note = document.createElement("p");
    note.className = "map-note";
    note.textContent = "A missing name is absent from that published list.";
    host.append(note);
  }
}

function renderAcrossList(rows, query) {
  const host = $("across-list");
  const count = $("across-count");
  host.replaceChildren();
  const folded = foldName(query);
  const matched = folded
    ? rows.filter((row) => row.key === closeKey(query) || foldName(row.label).includes(folded) || row.parts.some((part) => part.hit.spellings.some((spelling) => foldName(spelling).includes(folded)) || (part.hit.readings || []).some((reading) => foldName(reading).includes(folded))))
    : rows;
  const matchedRows = matched.length ? matched : rows;
  const shown = matchedRows.slice(0, 40);
  if (!rows.length) {
    count.textContent = "";
    return;
  }
  count.textContent = shown.length === matchedRows.length
    ? shown.length + (shown.length === 1 ? " name" : " names")
    : shown.length + " of " + matchedRows.length;
  const table = document.createElement("div");
  table.className = "across-rows";
  table.setAttribute("role", "list");
  for (const row of shown) {
    const line = document.createElement("div");
    line.className = "across-line";
    line.setAttribute("role", "listitem");
    const button = document.createElement("button");
    button.type = "button";
    button.className = "across-row-btn";
    button.setAttribute("aria-pressed", state.acrossPick === row.pick ? "true" : "false");
    const name = document.createElement("span");
    name.className = "across-name";
    const sexMark = state.sex === "all" ? " · " + (row.sex === "g" ? "girls" : "boys") : "";
    name.textContent = row.label + sexMark + " · " + scoreText(row.score);
    const meta = document.createElement("span");
    meta.className = "across-meta";
    meta.textContent = (row.countryScores || []).map((item) => {
      return item.name + " " + (item.score == null ? "absent" : scoreText(item.score));
    }).join(" · ");
    button.append(name, meta);
    button.addEventListener("click", () => {
      state.acrossPick = state.acrossPick === row.pick ? null : row.pick;
      renderAcross();
    });
    line.append(button, acrossFavButton(row));
    table.append(line);
    if (state.acrossPick === row.pick) {
      const detail = document.createElement("div");
      detail.className = "across-detail";
      for (const part of row.parts) {
        const bit = document.createElement("p");
        bit.textContent = supportLine(part);
        detail.append(bit);
      }
      table.append(detail);
    }
  }
  host.append(table);
}

function historyAsAcross(payload) {
  return {
    history: true,
    year: payload.to,
    from: payload.from,
    years: payload.years || [],
    g: payload.g || [],
    b: payload.b || [],
    names: (payload.names || []).map((row) => [row[0], row[4], row[1], row[2], row[3]]),
  };
}

async function ensureAcrossRoster(iso) {
  if (state.acrossRosters[iso]) return state.acrossRosters[iso];
  try {
    state.acrossRosters[iso] = historyAsAcross(await loadJson("data/history/" + iso.toLowerCase() + ".json"));
  } catch (error) {
    try {
      state.acrossRosters[iso] = await loadJson("data/rosters/" + iso.toLowerCase() + ".json");
    } catch (fallback) {
      state.acrossRosters[iso] = { year: null, names: [] };
    }
  }
  return state.acrossRosters[iso];
}

async function ensureAcrossReadings(iso) {
  if (iso !== "JP" && iso !== "KR") return null;
  if (state.acrossReadings[iso]) return state.acrossReadings[iso];
  try {
    const file = iso === "JP" ? "data/readings/jp-across.json" : "data/readings/" + iso.toLowerCase() + ".json";
    state.acrossReadings[iso] = await loadJson(file);
  } catch (error) {
    state.acrossReadings[iso] = {};
  }
  return state.acrossReadings[iso];
}

async function renderAcross() {
  if (state.view !== "names" || state.nameScope !== "across") return;
  if (!selectedAcross().length) ensureAcrossSeed();
  renderAcrossCountries();
  const chosen = selectedAcross();
  $("across-count").textContent = chosen.length < 2 ? "Add another country." : "";
  await Promise.all(chosen.map((iso) => ensureAcrossRoster(iso)));
  await Promise.all(chosen.map((iso) => ensureAcrossReadings(iso)));
  if (state.view !== "names" || state.nameScope !== "across") return;
  const query = $("across-query").value.trim();
  const passes = acrossSexPasses();
  const views = acrossViews(passes[0]);
  if (views.length < 2) {
    $("across-lookup").replaceChildren();
    $("across-count").textContent = "Add another country.";
    $("across-list").replaceChildren();
    return;
  }
  $("across-lookup").replaceChildren();
  if (query) {
    for (const sex of passes) paintAcrossLookup(acrossViews(sex), query, sex);
  }
  const rows = acrossRankedRows();
  if (query) {
    $("across-count").textContent = "";
    $("across-list").replaceChildren();
    return;
  }
  if (!rows.length) {
    $("across-count").textContent = "No shared name in these lists.";
    $("across-list").replaceChildren();
    return;
  }
  renderAcrossList(rows, query);
}

function bindNames() {
  $("name-stock").addEventListener("change", () => {
    state.nameStock = $("name-stock").value;
  });
  $("name-band").addEventListener("change", () => {
    state.nameBand = $("name-band").value;
  });
  $("name-suggest").addEventListener("click", () => {
    suggestName();
    renderFavourites();
  });
  $("name-query").addEventListener("input", lookupName);
  $("name-compare-query").addEventListener("input", lookupCompare);
  $("across-query").addEventListener("input", () => {
    state.acrossPick = null;
    renderAcross();
  });
  $("across-add").addEventListener("change", () => {
    const iso = $("across-add").value;
    if (!iso) return;
    if (!selectedAcross().includes(iso)) state.acrossIsos = [...selectedAcross(), iso];
    $("across-add").value = "";
    state.acrossPick = null;
    renderAcross();
  });
}

function applyView() {
  const sources = state.view === "sources" && !!state.country;
  const names = state.view === "names" && !!state.country;
  $("chart-view").hidden = sources || names;
  $("sources-view").hidden = !sources;
  $("names-view").hidden = !names;
  if (!names) {
    hideNameTip();
    const favs = $("name-favs");
    if (favs) favs.hidden = true;
  }
  const iso = state.iso || (state.index && state.index.featured) || "FR";
  $("tab-chart").href = "#/" + iso;
  $("tab-names").href = "#/" + iso + "/names";
  $("tab-sources").href = "#/" + iso + "/sources";
  $("tab-chart").setAttribute("aria-current", !sources && !names ? "true" : "false");
  $("tab-names").setAttribute("aria-current", names ? "true" : "false");
  $("tab-sources").setAttribute("aria-current", sources ? "true" : "false");
  if (!sources && !names && state.country) renderReadout(state.yearIndex);
  if (names) renderNames();
}

function renderCountry() {
  const country = state.country;
  document.title = country.name + " · Natale";
  $("chart").setAttribute(
    "aria-label",
    country.figures === "weights"
      ? "Share of the published " + (country.coverage || "list")
      : "Share of published " + (country.unit || "births")
  );
  $("view").hidden = false;
  $("status").textContent = "";
  $("cname").textContent = country.name;
  setBadge(country);
  const row = state.index.countries.find((country) => country.iso2 === state.iso);
  state.continent = continentOf(row);
  state.highlight = null;
  state.sex = "all";
  state.readoutKey = "";
  state.readoutPeriod = "";
  state.tipIndex = null;
  state.yearIndex = Math.max(0, activeSeries().length - 1);
  $("tip").hidden = true;
  renderSex();
  renderScript();
  drawChart();
  renderLegend();
  renderReadout(state.yearIndex);
  renderSources(country);
  renderMap();
  renderRank(true);
  applyView();
  maybeJumpToCountry();
}

async function show(iso) {
  const known = state.index.countries.some((country) => country.iso2 === iso);
  if (!known) {
    state.iso = null;
    state.country = null;
    $("view").hidden = true;
    $("sources-view").hidden = true;
    $("names-view").hidden = true;
    $("chart-view").hidden = false;
    document.title = "Natale";
    $("status").textContent = iso + " is not in this sample.";
    renderMap();
    renderRank();
    applyView();
    jumpToCountry = false;
    return;
  }
  if (state.country && state.iso === iso) {
    $("status").textContent = "";
    applyView();
    renderMap();
    renderRank();
    maybeJumpToCountry();
    return;
  }
  if (state.iso !== iso) {
    state.namePick = null;
    state.nameCompare = null;
    state.nameYear = null;
    if ($("name-compare-query")) $("name-compare-query").value = "";
    state.roster = null;
    state.rosterIso = null;
    state.tracks = null;
    state.tracksIso = null;
    state.acrossPick = null;
    if (iso !== "JP" && iso !== "CN" && iso !== "KR") state.script = "kanji";
  }
  state.iso = iso;
  if (state.nameScope === "across" && !state.acrossIsos.includes(iso)) {
    state.acrossIsos = [...state.acrossIsos, iso];
  }
  $("status").textContent = "Loading " + iso + "…";
  try {
    state.country = await loadJson("data/countries/" + iso.toLowerCase() + ".json");
  } catch (error) {
    state.country = null;
    $("view").hidden = true;
    $("names-view").hidden = true;
    $("status").textContent = "The figures did not load.";
    applyView();
    jumpToCountry = false;
    return;
  }
  if (state.iso !== iso) return;
  if (iso === "JP" || iso === "CN" || iso === "KR") {
    try {
      state.readings = await loadJson("data/readings/" + iso.toLowerCase() + ".json");
    } catch (error) {
      state.readings = null;
    }
    if (state.iso !== iso) return;
    state.readingsIso = iso;
  } else {
    state.readings = null;
    state.readingsIso = null;
  }
  renderCountry();
}

function bindChart() {
  const svg = $("chart");
  svg.tabIndex = 0;
  const plot = svg.parentElement;
  if (plot && typeof ResizeObserver !== "undefined") {
    const observer = new ResizeObserver(() => {
      const key = plot.clientWidth + "x" + plot.clientHeight;
      if (!plot.clientWidth || !plot.clientHeight || key === plot.dataset.drawn) return;
      plot.dataset.drawn = key;
      if (state.country && !$("chart-view").hidden) drawChart();
    });
    observer.observe(plot);
  }
  let chartFrame = 0;
  let chartPending = null;
  const move = (event) => {
    if (!state.country) return;
    chartPending = event;
    if (chartFrame) return;
    chartFrame = requestAnimationFrame(() => {
      chartFrame = 0;
      const current = chartPending;
      chartPending = null;
      if (!current || !state.country) return;
      const index = yearFromEvent(current);
      renderReadout(index);
      const tip = $("tip");
      if (state.tipIndex === index && tip && !tip.hidden) placeTip(tip, current);
      else {
        renderTip(index, current);
        state.tipIndex = index;
      }
    });
  };
  svg.addEventListener("pointermove", move);
  svg.addEventListener("pointerdown", move);
  svg.addEventListener("pointerleave", () => {
    chartPending = null;
    if (chartFrame) cancelAnimationFrame(chartFrame);
    chartFrame = 0;
    state.tipIndex = null;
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

function bindCountryJump() {
  const button = $("to-top");
  if (button) button.addEventListener("click", goToTop);
  window.addEventListener("scroll", syncTopArrow, { passive: true });
  window.addEventListener("resize", syncTopArrow);
  syncTopArrow();
}

async function main() {
  loadFavourites();
  bindChart();
  bindNames();
  bindCountryJump();
  window.addEventListener("storage", (event) => {
    if (event.key !== FAV_KEY) return;
    loadFavourites();
    if (state.view === "names") renderNames();
    else renderFavourites();
  });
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
  try {
    state.southAmerica = await loadJson("data/south-america.json");
  } catch (error) {
    state.southAmerica = null;
  }
  try {
    state.asia = await loadJson("data/asia.json");
  } catch (error) {
    state.asia = null;
  }
  try {
    state.africa = await loadJson("data/africa.json");
  } catch (error) {
    state.africa = null;
  }
  try {
    state.northAmerica = await loadJson("data/north-america.json");
  } catch (error) {
    state.northAmerica = null;
  }
  renderYears();
  const route = readHash();
  const query = readQuery();
  if (route) {
    state.view = route.view;
    await show(route.iso);
  } else {
    state.view = "chart";
    await show(query || state.index.featured);
  }
  window.addEventListener("hashchange", () => {
    const next = readHash();
    if (!next) {
      state.view = "chart";
      show(state.index.featured);
      return;
    }
    state.view = next.view;
    show(next.iso);
  });
}

main();
