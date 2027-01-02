{
const P = JSON.parse(document.getElementById("plan").textContent);
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[c]);
const TR = Object.keys(P.order);
const T = P.topics, I = P.items, D = P.days;
const IN_CLAUDE = !!window.claude?.use;
const hm = m => { const h = Math.floor(m / 60), r = m % 60; return h ? (r ? `${h} h ${r} m` : `${h} h`) : `${r} m`; };
const views = n => n >= 1e6 ? (n / 1e6).toFixed(1).replace(".0", "") + "M views" : n >= 1e3 ? Math.round(n / 1e3) + "K views" : n + " views";
const plural = (n, w) => `${n} ${w}${n === 1 ? "" : "s"}`;

/* ---------- saved progress: c[id] = [1 or 0, when], n[day key] = [text, when]. A day keeps its key when its date moves ---------- */
const KEY = "irj31-v3";
let S = {c: {}, n: {}};
const done = id => !!(S.c[id] && S.c[id][0]);
const noteOf = d => (S.n[d] && S.n[d][0]) || "";
const read = k => { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } };
const saveLocal = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} };

// Earlier versions of the plan saved ticks by position. Carry them over to the same problems.
function fromV2(days) {
  for (const [d, x] of Object.entries(days || {})) {
    const t = x.t || 1;
    for (const k of Object.keys(x.c || {})) { const id = P.old[d + "|" + k]; if (id && !S.c[id]) S.c[id] = [1, t]; }
    if ((x.n || "").trim() && !S.n[d]) S.n[d] = [x.n, t];
  }
}
{
  const v = read(KEY);
  if (v && v.c && v.n) S = v;
  else {
    fromV2(read("irj31-v2"));
    for (const [d, x] of Object.entries(read("irj31-v1") || {})) if ((x.n || "").trim() && !S.n[d]) S.n[d] = [x.n, 1];
    saveLocal();
  }
}
function merge(R) {
  let changed = false; const ahead = {c: false, n: []};
  for (const [k, kind] of [["c", "number"], ["n", "string"]]) {
    const a = S[k], b = (R && R[k]) || {};
    for (const id of new Set([...Object.keys(a), ...Object.keys(b)])) {
      const l = a[id]; let r = b[id];
      if (!Array.isArray(r) || typeof r[0] !== kind || typeof r[1] !== "number") r = null;
      if (r && (!l || r[1] > l[1])) { a[id] = [r[0], r[1]]; changed = true; }
      else if (l && (!r || l[1] > r[1])) { if (k === "c") ahead.c = true; else ahead.n.push(id); }
    }
  }
  return {changed, ahead: ahead.c || ahead.n.length > 0, parts: ahead};
}

/* ---------- days ---------- */
const pad = n => String(n).padStart(2, "0");
const now = new Date(), TODAY = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
const real = D.findIndex(d => d.date === TODAY);
const TI = real >= 0 ? real : TODAY < D[0].date ? 0 : D.length - 1;
let cur = TI;
const core = d => d.blocks.filter(b => !b.opt).flatMap(b => b.items);
const count = ids => [ids.filter(done).length, ids.length];
const coreOf = id => T[id].items.filter(i => !I[i].opt);
const finished = id => coreOf(id).every(done);

function meters() {
  $("meters").innerHTML = TR.map(k => {
    const [a, n] = count(P.count[k]);
    return `<div style="--c:var(--${k});--p:${n ? a / n * 100 : 0}%"><b>${esc(P.tracks[k])}</b><span>${a} of ${n}</span><i></i></div>`;
  }).join("");
}
function chip(d, i) {
  const [a, n] = count(core(d)), [w, num] = d.label.split(" ");
  return `<button class="chip${i === real ? " today" : ""}" data-day="${i}" aria-pressed="${i === cur}" style="--p:${n ? a / n * 100 : 0}%" aria-label="${esc(d.long)}, ${esc(d.theme)}, ${a} of ${n} done">
    <span>${w}</span><strong>${+num}</strong><span>${esc(P.short[d.focus])}</span><span class="dots">${d.dots.map(k => `<i style="--c:var(--${k})"></i>`).join("")}</span></button>`;
}
function strip() {
  let m = "";
  $("strip").innerHTML = D.map((d, i) => {
    const mon = d.label.split(" ")[2], sep = mon !== m ? `<span class="mon">${mon}</span>` : ""; m = mon;
    return sep + chip(d, i);
  }).join("");
}
function center() { const s = $("strip"), c = s.querySelector(`[data-day="${cur}"]`); if (c) s.scrollLeft = c.offsetLeft - s.offsetLeft - s.clientWidth / 2 + c.clientWidth / 2; }

/* ---------- one item with its links ---------- */
const WORD = {lc: "LeetCode", nc: "NeetCode, free", sol: "Solution", open: "Open", read: "Read"};
function link(l, j) {
  const w = l.k === "watch" ? (j ? "Also " : "Watch ") + (l.d || "") + (l.l ? `, ${l.l}` : "") : WORD[l.k];
  return `<a class="${l.k === "watch" && j ? "alt" : ""}" href="${esc(l.u)}" target="_blank" rel="noopener" title="${esc([l.n, l.c].filter(Boolean).join(", "))}">${esc(w.trim())}</a>`;
}
function row(id, at) {
  const i = I[id], on = done(id), uid = at + "-" + id, w = i.links.find(l => l.k === "watch"), r = i.links.find(l => l.k === "open" || l.k === "read");
  const sub = w ? `${w.c}: ${w.n}` : r ? r.n : "";
  return `<div class="it${on ? " on" : ""}" data-row="${id}" style="--c:var(--${i.tr})"><input type="checkbox" id="${uid}" data-id="${id}"${on ? " checked" : ""}>
    <label for="${uid}"><span class="t">${esc(i.t)}</span>${i.tag ? `<em>${esc(i.tag)}</em>` : ""}${sub ? `<small>${esc(sub)}</small>` : ""}</label>
    <span class="go">${i.links.map((l, j) => link(l, i.links.slice(0, j).some(x => x.k === "watch") ? j : 0)).join("")}</span></div>`;
}

/* ---------- key ideas ---------- */
const list = a => `<ul>${a.map(x => `<li>${esc(x)}</li>`).join("")}</ul>`;
function know(id, open) {
  const t = T[id];
  return `<details class="know" ${open ? "open" : ""}><summary>${esc(t.name)}</summary><div class="in"><p>${esc(t.what)}</p>
    <p><b>${t.track === "dsa" ? "How to spot it" : "When it comes up"}:</b> ${esc(t.spot)}</p>
    ${t.code ? `<pre tabindex="0">${esc(t.code)}</pre>` : ""}<div><h4>Remember</h4>${list(t.remember)}</div>
    ${t.watch.length ? `<div><h4>Watch out</h4>${list(t.watch)}</div>` : ""}
    ${t.say ? `<div><h4>Say it like this</h4><p>“${esc(t.say)}”</p></div>` : ""}${t.fact ? `<div><h4>Good to know</h4><p>${esc(t.fact)}</p></div>` : ""}</div></details>`;
}
const dayOf = k => D.findIndex(d => d.key === k);
// A note can outlive its day, if the day was dropped from the plan. Show the date it was written for
const dayName = k => { const d = D[dayOf(k)]; return d ? `${d.label}: ${d.theme}` : new Date(k + "T12:00").toLocaleDateString([], {weekday: "short", day: "numeric", month: "short"}); };
const asks = k => (D[dayOf(k)]?.dots || []).includes("dsa") ? ["The pattern in one line", "What tripped me up", "Solve again", "Look up"] : ["In one sentence", "What tripped me up", "Go over again", "Look up"];
const prompts = k => `<div class="asks">${asks(k).map(p => `<button data-ask="${esc(p)}" data-for="${k}">${esc(p)}</button>`).join("")}</div>`;

/* ---------- day view ---------- */
function renderDay() {
  const d = D[cur];
  $("when").textContent = d.long + (cur === real ? ", today" : "");
  $("dtitle").textContent = d.theme;
  dayMeta();
  $("prev").disabled = cur === 0; $("next").disabled = cur === D.length - 1; $("gotoday").hidden = cur === TI;
  const mixed = new Set(d.blocks.map(b => b.track)).size > 1;
  const at = d.blocks.findIndex(b => b.kind === "solve" && !b.opt);
  $("blocks").innerHTML = d.blocks.map((b, j) => (j === at ? HOW() : "") + `<section class="blk" style="--c:var(--${b.track})"><header>${mixed ? '<i class="dot"></i>' : ""}<h2>${esc(b.title)}</h2>${b.sub ? `<span class="mut">${esc(b.sub)}</span>` : ""}
    <span class="r">${b.kind === "solve" && !b.opt ? `<button class="btn low" data-timer></button>` : ""}<span class="mut">${b.opt ? "Optional" : hm(b.minutes)}</span></span></header>${b.items.map(i => row(i, "d")).join("")}</section>`).join("") + late() + (cur < D.length - 1 ? `<p><button class="btn" data-day="${cur + 1}">Next: ${esc(D[cur + 1].label)}, ${esc(D[cur + 1].theme)}</button></p>` : "");
  $("note").dataset.note = d.key;
  if (document.activeElement !== $("note")) $("note").value = noteOf(d.key);
  $("asks").innerHTML = prompts(d.key);
  $("ideas").innerHTML = d.topics.length ? `<h2>Key ideas</h2>` + d.topics.map((t, j) => know(t, j === 0)).join("") : `<h2>For today</h2>` + P.tips.slice(0, 2).map((x, j) => tip(x, j === 0)).join("");
  document.querySelectorAll(".chip").forEach(c => c.setAttribute("aria-pressed", String(+c.dataset.day === cur)));
  mini(); paintTimer();
}
function dayMeta() {
  const d = D[cur], [a, n] = count(core(d));
  $("dmeta").textContent = `${d.dots.length > 1 ? `DSA, then ${P.tracks[d.focus]}` : P.focus[d.focus]}, ${hm(d.minutes)}. ${a} of ${n} done.`;
}
function late() {
  if (cur !== TI) return "";
  const L = D.slice(0, TI).map((d, i) => [d, i, core(d).filter(x => !done(x) && ["learn", "solve", "do"].includes(I[x].k))]).filter(x => x[2].length);
  if (!L.length) return "";
  return `<details class="blk"><summary><h2>Left from earlier days</h2><span class="mut small">${plural(L.reduce((s, x) => s + x[2].length, 0), "item")}</span></summary>
    ${L.map(([d, i, ids]) => `<p style="margin:14px 0 4px"><button class="link" data-day="${i}">${esc(d.label)}: ${esc(d.theme)}</button></p>${ids.map(x => row(x, "l")).join("")}`).join("")}</details>`;
}
const tip = (x, open) => `<details class="know" ${open ? "open" : ""}><summary>${esc(x.name)}</summary><div class="in">${list(x.list)}</div></details>`;
function go(i) { cur = Math.max(0, Math.min(D.length - 1, i)); if (location.hash !== "#day") location.hash = "day"; else route(); center(); }

const HOW = () => `<details class="how" ${read("irj31-how") === 0 ? "" : "open"}><summary>How to work through the problems</summary><ol>${P.method.map(x => `<li>${esc(x)}</li>`).join("")}</ol></details>`;

/* 20-minute timer for one problem */
let tEnd = 0, tH = 0, tOver = false;
const title = document.title;
function paintTimer() {
  const s = Math.max(0, Math.round((tEnd - Date.now()) / 1000)), x = tH ? `Stop ${Math.floor(s / 60)}:${pad(s % 60)}` : tOver ? "Time's up: watch the solution" : "Start 20 min";
  document.querySelectorAll("[data-timer]").forEach(b => { if (b.textContent !== x) b.textContent = x; });
}
function timer() {
  document.title = title;
  if (tH || tOver) { clearInterval(tH); tH = 0; tOver = false; }
  else { tEnd = Date.now() + 12e5; tH = setInterval(() => { if (Date.now() >= tEnd) { clearInterval(tH); tH = 0; tOver = true; document.title = "Time's up"; } paintTimer(); }, 500); }
  paintTimer();
}

/* ---------- network map ---------- */
const G = {tr: D[TI].focus in P.order ? D[TI].focus : "dsa", sel: null, k: 1, x: 0, y: 0, p: {}, tall: false, W: 0, H: 0};
const R = 21, RS = 32;
function layout(tr, W, H, tall, px, py) {
  const ids = P.order[tr], cs = ids.map(i => T[i].pos[0]), rs = ids.map(i => T[i].pos[1]), c1 = Math.max(...cs) || 1, r0 = Math.min(...rs), r1 = Math.max(...rs), p = {};
  if (tall) {
    const rows = {}; ids.forEach(i => (rows[T[i].pos[0]] ||= []).push(i));
    for (const [c, a] of Object.entries(rows)) a.sort((x, y) => T[x].pos[1] - T[y].pos[1]).forEach((i, j) => p[i] = [W * (j + .5) / a.length, py + (+c) * H]);
  } else ids.forEach(i => p[i] = [px + T[i].pos[0] / c1 * (W - 2 * px), r1 > r0 ? py + (T[i].pos[1] - r0) / (r1 - r0) * (H - 2 * py) : H / 2]);
  return p;
}
// Lines run center to center; a black disc behind each topic trims them
function curve([x1, y1], [x2, y2], tall, skip) {
  if (tall) { const d = (y2 - y1) * .42, off = skip ? 64 : 0; return `M${x1} ${y1}C${x1 + off} ${y1 + d} ${x2 + off} ${y2 - d} ${x2} ${y2}`; }
  const d = (x2 - x1) * .42; return `M${x1} ${y1}C${x1 + d} ${y1} ${x2 - d} ${y2} ${x2} ${y2}`;
}
// A topic can need one from another map. The panel lists those, and the lines stay within this map
const links = tr => P.order[tr].flatMap(id => T[id].needs.filter(n => T[n].track === tr).map(n => [n, id]));
const skip = (a, b) => T[b].pos[0] - T[a].pos[0] > 1;
function up(id, s = new Set()) { T[id].needs.forEach(n => { if (!s.has(n)) { s.add(n); up(n, s); } }); return s; }
const opens = id => P.study.filter(x => T[x].needs.includes(id));
const nowTopics = () => new Set(real >= 0 ? D[real].topics : []);

function drawNet() {
  const el = $("net"), W = el.clientWidth; if (!W) return;
  const tall = innerWidth <= 860, cs = P.order[G.tr].map(i => T[i].pos[0]), rs = P.order[G.tr].map(i => T[i].pos[1]);
  const step = 140, H = tall ? Math.max(...cs) * step + 150 : Math.round(Math.max(480, Math.min(700, (Math.max(...rs) - Math.min(...rs)) * 108 + 170)));
  const same = G.for === G.tr && G.tall === tall, to = same && G.W === W ? null : tall ? layout(G.tr, W, step, true, 0, 50) : layout(G.tr, W, H - 48, false, 74, 50);
  if (to && !same) { cancelAnimationFrame(raf); G.p = to; } // a slide still running would bring back the old map's positions
  Object.assign(G, {W, H, tall, for: G.tr});
  if (to && same) { $("svg").setAttribute("height", H); glide(to); paintNet(); return; }
  el.style.setProperty("--c", `var(--${G.tr})`);
  const lines = links(G.tr).map(([a, b]) => `<path class="edge" data-a="${a}" data-b="${b}"/>`).join("");
  const today = nowTopics();
  const nodes = P.order[G.tr].map(id => {
    const t = T[id], n = t.items.length;
    const sats = t.items.map((i, j) => { const a = -Math.PI / 2 + j / n * 2 * Math.PI; return `<circle class="sat" data-sat="${i}" cx="${(Math.cos(a) * RS).toFixed(1)}" cy="${(Math.sin(a) * RS).toFixed(1)}" r="${n > 12 ? 3 : 3.6}"><title>${esc(I[i].t)}</title></circle>`; }).join("");
    return `<g class="node${today.has(id) ? " now" : ""}" data-t="${id}" tabindex="0" role="button"><circle class="hit" r="44"/>${sats}<circle class="core" r="${R}"/><circle class="fill" r="0"/>
      ${t.label.map((x, j) => `<text y="${RS + 21 + j * 17}">${esc(x)}</text>`).join("")}<text class="n" y="${RS + 21 + t.label.length * 17}"></text></g>`;
  }).join("");
  $("svg").setAttribute("height", H); $("svg").innerHTML = `<g id="world">${lines}${P.order[G.tr].map(id => `<circle class="mask" data-m="${id}" r="${RS + 7}"/>`).join("")}${nodes}</g>`;
  moveNet(); paintNet();
}
let raf = 0;
function glide(to) {
  cancelAnimationFrame(raf); const from = G.p, t0 = performance.now(), ms = document.hidden || matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 320;
  const step = () => {
    const u = ms ? Math.min(1, (performance.now() - t0) / ms) : 1, e = 1 - (1 - u) ** 3, p = {};
    for (const id in to) { const a = from[id] || to[id], b = to[id]; p[id] = [a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e]; }
    G.p = p; moveNet(); if (u < 1) raf = requestAnimationFrame(step);
  };
  step();
}
function moveNet() {
  $("svg").querySelectorAll(".node").forEach(n => { const [x, y] = G.p[n.dataset.t]; n.setAttribute("transform", `translate(${x.toFixed(1)},${y.toFixed(1)})`); });
  $("svg").querySelectorAll(".mask").forEach(m => { const [x, y] = G.p[m.dataset.m]; m.setAttribute("cx", x); m.setAttribute("cy", y); });
  $("svg").querySelectorAll(".edge").forEach(e => { const {a, b} = e.dataset; e.setAttribute("d", curve(G.p[a], G.p[b], G.tall, skip(a, b))); });
  $("world")?.setAttribute("transform", `translate(${G.x},${G.y}) scale(${G.k})`);
}
function paintNet() {
  if (!$("world")) return;
  const today = nowTopics(), sel = G.sel && T[G.sel].track === G.tr ? G.sel : null;
  const back = sel ? up(sel) : new Set(), next = sel ? opens(sel) : [], keep = new Set([sel, ...back, ...next]);
  $("svg").classList.toggle("pick", !!sel);
  $("svg").querySelectorAll(".node").forEach(n => {
    const id = n.dataset.t, [a, k] = count(T[id].items), p = k ? a / k : 0;
    n.classList.toggle("sel", id === sel); n.classList.toggle("keep", keep.has(id));
    n.querySelector(".fill").setAttribute("r", (p * (R - 3)).toFixed(1));
    n.querySelector(".n").textContent = `${a} of ${k}` + (today.has(id) ? ", today" : "");
    n.setAttribute("aria-label", `${T[id].name}, ${a} of ${k} done`);
    n.querySelectorAll(".sat").forEach(s => s.classList.toggle("on", done(s.dataset.sat)));
  });
  $("svg").querySelectorAll(".edge").forEach(e => {
    const {a, b} = e.dataset, path = sel && keep.has(a) && (back.has(b) || b === sel), nx = a === sel;
    e.classList.toggle("lit", finished(a)); e.classList.toggle("path", !!path); e.classList.toggle("keep", !!(path || nx));
  });
}
function panel() {
  const id = G.sel, el = $("panel"), was = el.hidden; el.hidden = !id; $("maprow").classList.toggle("open", !!id); document.body.classList.toggle("sheet", !!id);
  if (was !== !id && !G.tall && G.W) { G.k = 1; G.x = G.y = 0; drawNet(); }
  if (!id) return;
  const t = T[id], first = D[t.days[0]], L = t.items.filter(i => I[i].k === "learn"), X = t.items.filter(i => I[i].k === "solve" && !I[i].opt), Z = t.items.filter(i => I[i].k === "solve" && I[i].opt), O = t.items.filter(i => I[i].k === "do");
  const names = a => a.map(x => `<button class="link" data-pick="${x}">${esc(T[x].name)}</button>`).join(", ");
  const part = (h, a) => a.length ? `<section><h3>${h}</h3>${a.map(i => row(i, "m")).join("")}</section>` : "";
  el.innerHTML = `<button class="btn sq" id="shut" aria-label="Close">✕</button><h2>${esc(t.name)}</h2><p style="margin-top:8px">${esc(t.what)}</p>
    <p style="margin-top:10px"><b>${t.track === "dsa" ? "How to spot it" : "When it comes up"}:</b> ${esc(t.spot)}</p>
    <div class="near"><p><span class="mut">Planned for</span> ${t.days.map(i => `<button class="link" data-day="${i}">${esc(D[i].label)}</button>`).join(", ")}</p>
    ${t.needs.length ? `<p><span class="mut">Learn first:</span> ${names(t.needs)}</p>` : `<p class="mut">${t.track === "dsa" ? "The roadmap starts here." : "You can start here."}</p>`}${opens(id).length ? `<p><span class="mut">Leads to:</span> ${names(opens(id))}</p>` : ""}
    <p><button class="link" data-know="${id}">Key ideas and tips</button></p></div>${part("Learn", L)}${part("Solve", X)}${part("Do", O)}${part("Stretch, optional", Z)}`;
}
function pick(id, move) {
  if (T[id].track !== G.tr) { G.tr = T[id].track; G.k = 1; G.x = G.y = 0; G.sel = id; renderMap(); return; }
  G.sel = id; paintNet(); panel(); $("panel").scrollTop = 0;
  if (innerWidth <= 1080) { const r = $("svg").querySelector(`[data-t="${id}"] .core`).getBoundingClientRect(); scrollBy({top: r.top + r.height / 2 - innerHeight * .18, behavior: "smooth"}); }
}
function renderMap() {
  $("maptabs").innerHTML = TR.map(k => `<button data-tr="${k}" aria-pressed="${k === G.tr}" style="--c:var(--${k})"><i class="dot"></i>${esc(P.tracks[k])}</button>`).join("");
  const nc = P.order.dsa.flatMap(id => T[id].items).filter(i => I[i].k === "solve");
  $("mapsub").innerHTML = G.tr === "dsa"
    ? `The order follows the <a href="https://neetcode.io/roadmap" target="_blank" rel="noopener">NeetCode roadmap</a>. <span id="nc150">${count(nc)[0]} of ${nc.length} problems solved.</span>`
    : esc(P.source[G.tr]).replace(/\[(.+?)\]\((https:[^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
  if (G.sel && T[G.sel].track !== G.tr) G.sel = null;
  panel(); drawNet();
}
function mini() {
  const d = D[cur], tr = d.focus in P.order ? d.focus : "dsa", el = $("mini"), W = el.clientWidth || 380, H = 132, p = layout(tr, W, H, false, 16, 16), on = new Set(d.topics);
  el.style.setProperty("--c", `var(--${tr})`); el.dataset.tr = tr;
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" aria-hidden="true">${links(tr).map(([a, b]) => `<path class="edge${finished(a) ? " lit" : ""}" d="${curve(p[a], p[b], false)}"/>`).join("")}
    ${P.order[tr].map(id => { const [a, k] = count(T[id].items), [x, y] = p[id], q = on.has(id); return `<circle cx="${x}" cy="${y}" r="${q ? 8 : 5}" fill="${a === k ? "var(--c)" : "#000"}" stroke="${q ? "var(--ink)" : a ? "var(--c)" : "#6a6864"}" stroke-width="${q ? 2.5 : 1.5}"/>`; }).join("")}</svg>`;
}

/* drag to move, pinch or buttons to zoom, drag a circle to pull it around */
{
  const el = $("net"); let g = null;
  const zoom = (f, cx, cy) => { const k = Math.max(.6, Math.min(3, G.k * f)), q = k / G.k; G.x = cx - (cx - G.x) * q; G.y = cy - (cy - G.y) * q; G.k = k; moveNet(); };
  el.addEventListener("pointerdown", e => {
    if (e.button || e.target.closest(".zoom")) return;
    const n = e.target.closest(".node");
    g = {id: n && n.dataset.t, x: e.clientX, y: e.clientY, gx: G.x, gy: G.y, at: n && [...G.p[n.dataset.t]], moved: false};
    if (!G.tall) el.setPointerCapture(e.pointerId);
  });
  el.addEventListener("pointermove", e => {
    if (!g || G.tall) return;
    const dx = e.clientX - g.x, dy = e.clientY - g.y; if (!g.moved && Math.hypot(dx, dy) < 5) return;
    g.moved = true; el.classList.add("grab");
    if (g.id) G.p[g.id] = [g.at[0] + dx / G.k, g.at[1] + dy / G.k]; else { G.x = g.gx + dx; G.y = g.gy + dy; }
    moveNet();
  });
  const end = e => { el.classList.remove("grab"); if (g && !g.moved && e.type === "pointerup") { if (g.id) pick(g.id); else if (G.sel) { G.sel = null; panel(); paintNet(); } } g = null; };
  el.addEventListener("pointerup", end); el.addEventListener("pointercancel", end);
  el.addEventListener("wheel", e => { if (!e.ctrlKey && !e.metaKey || G.tall) return; e.preventDefault(); const b = el.getBoundingClientRect(); zoom(Math.exp(-e.deltaY * .01), e.clientX - b.left, e.clientY - b.top); }, {passive: false});
  el.addEventListener("keydown", e => { const n = e.target.closest(".node"); if (n && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); pick(n.dataset.t); } });
  $("zin").addEventListener("click", () => zoom(1.3, G.W / 2, G.H / 2));
  $("zout").addEventListener("click", () => zoom(1 / 1.3, G.W / 2, G.H / 2));
  $("zre").addEventListener("click", () => { G.k = 1; G.x = G.y = 0; G.W = 0; drawNet(); });
}

/* ---------- videos ---------- */
let VT = "all";
const ytId = u => { try { return new URL(u).searchParams.get("v"); } catch (e) { return null; } };
function vid(id, l, j) {
  const on = done(id), v = ytId(l.u);
  return `<div class="vid${on ? " on" : ""}${j ? " alt" : ""}" data-row="${id}" style="--c:var(--${I[id].tr})">${j ? "" : `<input type="checkbox" data-id="${id}" aria-label="Watched: ${esc(l.n)}"${on ? " checked" : ""}>`}
    <a href="${esc(l.u)}" target="_blank" rel="noopener"><span class="shot">${v && !IN_CLAUDE ? `<img loading="lazy" alt="" referrerpolicy="no-referrer" src="https://i.ytimg.com/vi/${esc(v)}/mqdefault.jpg">` : ""}${l.d ? `<b>${esc(l.d)}</b>` : ""}</span>
    <span class="w">${esc(l.n)}<small>${j ? "Optional. " : ""}${esc(l.c)}${l.v ? `, ${views(l.v)}` : ""}${l.l ? `, in ${esc(l.l)}` : ""}</small></span></a></div>`;
}
function renderVideos() {
  $("vtabs").innerHTML = ["all", ...TR].map(k => `<button data-vt="${k}" aria-pressed="${k === VT}" style="--c:var(--${k})">${k === "all" ? "All" : `<i class="dot"></i>${esc(P.tracks[k])}`}</button>`).join("");
  const q = $("q").value.trim().toLowerCase(), hide = $("hide").checked;
  const hit = (t, i) => !q || [t.name, i.t, ...i.links.map(l => (l.n || "") + " " + (l.c || ""))].join(" ").toLowerCase().includes(q);
  const html = P.study.filter(id => VT === "all" || T[id].track === VT).map(id => {
    const t = T[id], ok = t.items.filter(i => hit(t, I[i]) && !(hide && done(i)));
    const A = ok.filter(i => I[i].links.some(l => l.k === "watch")), B = ok.filter(i => I[i].links.some(l => l.k === "sol"));
    if (!A.length && !B.length) return "";
    const day = t.days[0];
    return `<section class="vt" style="--c:var(--${t.track})"><div><h2><i class="dot"></i>${esc(t.name)}</h2><p class="mut"><button class="link" data-day="${day}">${esc(D[day].label)}</button></p></div><div>
      <div class="vids">${A.map(i => I[i].links.filter(l => l.k === "watch").map((l, j) => vid(i, l, j)).join("")).join("")}</div>
      ${B.length ? `<details class="sols" ${q ? "open" : ""}><summary>${plural(B.length, "solution video")}, one per problem</summary>${B.map(i => row(i, "v")).join("")}</details>` : ""}</div></section>`;
  }).join("");
  $("vlist").innerHTML = html || `<p class="empty">${hide && !q ? "You've watched everything here." : "Nothing matches. Try a topic, like “graphs”, or a channel."}</p>`;
}

/* ---------- notes ---------- */
let KT = D[TI].focus in P.order ? D[TI].focus : "dsa", openKnow = null;
function renderNotes() {
  const d = D[TI], t = $("note2"); t.dataset.note = d.key;
  $("n2l").textContent = real >= 0 ? `Today, ${d.label}` : d.label;
  if (document.activeElement !== t) t.value = noteOf(d.key);
  $("asks2").innerHTML = prompts(d.key);
  const old = Object.keys(S.n).filter(k => k !== d.key && noteOf(k).trim()).sort().reverse();
  $("olds").innerHTML = old.length ? `<h2 style="margin:26px 0 10px">Earlier notes</h2>` + old.map(k => { const i = dayOf(k); return `<div class="old">${i >= 0 ? `<button class="link" data-day="${i}">${esc(dayName(k))}</button>` : `<b>${esc(dayName(k))}</b>`}<p>${esc(noteOf(k))}</p></div>`; }).join("") : `<p class="mut small" style="margin-top:18px">Notes from other days will collect here.</p>`;
  renderKnow();
}
function renderKnow() {
  $("ktabs").innerHTML = [...TR, "tips"].map(k => `<button data-kt="${k}" aria-pressed="${k === KT}" style="--c:var(--${k})">${k === "tips" ? "Interview tips" : `<i class="dot"></i>${esc(P.tracks[k])}`}</button>`).join("");
  const q = $("kq").value.trim().toLowerCase(), today = new Set(D[TI].topics);
  if (q) {
    const a = P.study.filter(id => { const t = T[id]; return [t.name, t.what, t.spot, t.say, t.fact, ...t.remember, ...t.watch].join(" ").toLowerCase().includes(q); });
    const b = P.tips.filter(x => (x.name + x.list.join(" ")).toLowerCase().includes(q));
    $("klist").innerHTML = a.map(id => know(id, a.length < 4)).join("") + b.map(x => tip(x, true)).join("") || `<p class="empty">Nothing matches.</p>`;
    return;
  }
  const ids = P.study.filter(id => KT !== "tips" && T[id].track === KT), first = openKnow || ids.find(i => today.has(i)) || ids[0];
  $("klist").innerHTML = KT === "tips" ? P.tips.map((x, j) => tip(x, j === 0)).join("") : ids.map(id => know(id, id === first)).join("");
}

/* ---------- views ---------- */
const V = ["day", "map", "videos", "notes"], OLD = {today: "day", journal: "notes", resources: "videos"};
const view = () => { const h = location.hash.slice(1); return V.includes(h) ? h : OLD[h] || "day"; };
let shown = "";
function route() {
  const v = view();
  V.forEach(x => { $("v-" + x).hidden = x !== v; const a = $("nav-" + x); if (x === v) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
  $("days").hidden = v !== "day"; if (v !== "map") document.body.classList.remove("sheet");
  ({day: renderDay, map: renderMap, videos: renderVideos, notes: renderNotes})[v]();
  if (shown !== v) { scrollTo(0, 0); if (v === "day") center(); } shown = v;
}
function paintAll() { meters(); strip(); const y = scrollY; route(); scrollTo(0, y); if (view() === "day") center(); }

/* ---------- changes ---------- */
function tick(id, on) {
  S.c[id] = [on ? 1 : 0, Date.now()]; saveLocal();
  document.querySelectorAll(`[data-id="${id}"]`).forEach(x => { x.checked = on; });
  document.querySelectorAll(`[data-row="${id}"]`).forEach(x => x.classList.toggle("on", on));
  meters();
  D.forEach((d, i) => { if (d.blocks.some(b => b.items.includes(id))) { const c = $("strip").querySelector(`[data-day="${i}"]`), [a, n] = count(core(d)); if (c) c.style.setProperty("--p", `${n ? a / n * 100 : 0}%`); } });
  if (view() === "day") { dayMeta(); mini(); }
  if (view() === "map") { paintNet(); if (G.tr === "dsa" && $("nc150")) { const nc = P.order.dsa.flatMap(x => T[x].items).filter(i => I[i].k === "solve"); $("nc150").textContent = `${count(nc)[0]} of ${nc.length} problems solved.`; } }
  sync("c");
}
function write(d, text) {
  S.n[d] = [text, Date.now()]; saveLocal();
  document.querySelectorAll(`[data-note="${d}"]`).forEach(t => { if (t !== document.activeElement && t.value !== text) t.value = text; });
  sync("n", d);
}
document.addEventListener("change", e => { const x = e.target; if (x.dataset && x.dataset.id) tick(x.dataset.id, x.checked); });
document.addEventListener("input", e => { const x = e.target; if (x.dataset && x.dataset.note) write(x.dataset.note, x.value); });
document.addEventListener("error", e => { if (e.target.matches && e.target.matches(".shot img")) e.target.remove(); }, true);
document.addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b) return; const s = b.dataset;
  if (s.day !== undefined) go(+s.day);
  else if (s.timer !== undefined) timer();
  else if (s.pick) pick(s.pick);
  else if (s.know) { KT = T[s.know].track; openKnow = s.know; $("kq").value = ""; location.hash = "notes"; }
  else if (s.vt) { VT = s.vt; renderVideos(); }
  else if (s.kt) { KT = s.kt; openKnow = null; $("kq").value = ""; renderKnow(); }
  else if (b.id === "shut") { G.sel = null; panel(); paintNet(); }
  else if (b.id === "mini") { G.tr = s.tr; G.sel = D[cur].topics.find(t => T[t].track === G.tr) || null; location.hash = "map"; }
  else if (s.tr) { G.tr = s.tr; G.sel = null; G.k = 1; G.x = G.y = 0; renderMap(); }
  else if (s.ask) {
    const t = document.querySelector(`section:not([hidden]) textarea[data-note="${s.for}"]`), v = t.value.replace(/\s+$/, "");
    t.value = (v ? v + "\n" : "") + s.ask + ": "; t.focus(); t.setSelectionRange(t.value.length, t.value.length); write(s.for, t.value);
  }
});
$("prev").addEventListener("click", () => go(cur - 1));
$("next").addEventListener("click", () => go(cur + 1));
$("gotoday").addEventListener("click", () => go(TI));
$("q").addEventListener("input", renderVideos);
$("hide").addEventListener("change", renderVideos);
$("kq").addEventListener("input", renderKnow);
document.addEventListener("toggle", e => { if (e.target.className === "how") try { localStorage.setItem("irj31-how", e.target.open ? "1" : "0"); } catch (x) {} }, true);
$("copy").addEventListener("click", async () => {
  const txt = Object.keys(S.n).filter(k => noteOf(k).trim()).sort().map(k => `${dayName(k)}\n${noteOf(k)}`).join("\n\n");
  try { await navigator.clipboard.writeText(txt || "No notes yet"); $("copy").textContent = "Copied"; } catch (e) { $("copy").textContent = "Couldn't copy"; }
  setTimeout(() => $("copy").textContent = "Copy all", 1800);
});
addEventListener("hashchange", route);
{ let w = innerWidth; addEventListener("resize", () => { if (innerWidth === w) return; w = innerWidth; if (view() === "map") { G.k = 1; G.x = G.y = 0; drawNet(); panel(); } if (view() === "day") mini(); }); }

/* ---------- saving beyond this browser ---------- */
const say = t => { $("save").textContent = t; $("save").classList.toggle("calm", /^(Saved|Synced|Syncing|Loading)/.test(t)); };
let sync = () => {};

// In Claude: private documents in the viewer's own space
async function claudeStore() {
  const [db, user] = await Promise.all([window.claude.use("db"), window.claude.use("user")]); if (!db || !user) return;
  const uid = await user.id(); if (!uid) return;
  const base = `data/users/${uid}`, dirty = {c: false, n: new Set()}; let live = false, busy = false, again = false, h = 0;
  async function flush() {
    if (!live) return; if (busy) { again = true; return; } busy = true;
    try {
      if (dirty.c) { dirty.c = false; await db.doc(`${base}/v3-ticks`).set({v: 3, k: "ticks", c: S.c}); }
      for (const d of [...dirty.n]) { dirty.n.delete(d); await db.doc(`${base}/v3-n-${d}`).set({v: 3, k: "note", d, n: S.n[d][0], t: S.n[d][1]}); }
      say("Saved to your Claude account");
    } catch (e) { say("Saved in this browser only"); }
    busy = false; if (again) { again = false; flush(); }
  }
  sync = (k, d) => { if (k === "c") dirty.c = true; else dirty.n.add(d); clearTimeout(h); h = setTimeout(flush, 600); };
  say("Loading your progress…");
  db.collection(base).onSnapshot(snap => {
    const r = {c: {}, n: {}}, v2 = {}; let has = false;
    snap.docs.forEach(x => { const v = x.data(); if (!v) return;
      if (v.v === 3 && v.k === "ticks") { r.c = v.c || {}; has = true; } else if (v.v === 3 && v.k === "note") { r.n[v.d] = [v.n || "", v.t || 1]; has = true; }
      else if (v.v === 2 && v.d) v2[v.d] = {c: v.c, n: v.n, t: 1}; });
    if (!has) fromV2(v2);
    const m = merge(r);
    if (m.changed || !has && Object.keys(v2).length) { saveLocal(); paintAll(); }
    if (snap.metadata && snap.metadata.fromCache) return;
    live = true; say("Saved to your Claude account");
    if (m.parts.c) dirty.c = true; m.parts.n.forEach(d => dirty.n.add(d)); if (m.ahead) flush();
  }, () => say("Saved in this browser"));
}

// On GitHub Pages: one JSON file in a private repo, using a token the owner pastes once per browser
function githubStore() {
  const repo = "https://api.github.com/repos/rajryadav4/interview-roadmap-data/contents/", K = "irj31-gh-token";
  let tok = null, sha = null, h = 0, busy = false, again = false, last = 0; try { tok = localStorage.getItem(K); } catch (e) {}
  const enc = s => { const b = new TextEncoder().encode(s); let r = ""; for (let i = 0; i < b.length; i += 32768) r += String.fromCharCode.apply(null, b.subarray(i, i + 32768)); return btoa(r); };
  const dec = s => new TextDecoder().decode(Uint8Array.from(atob(s.replace(/\s/g, "")), c => c.charCodeAt(0)));
  const call = (file, body, t = tok) => fetch(repo + file, {method: body ? "PUT" : "GET", cache: "no-store", body: body && JSON.stringify(body),
    headers: {Authorization: `Bearer ${t}`, Accept: "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}});
  const get = async file => { const r = await call(file); if (r.status === 404) return null; if (!r.ok) throw r; const j = await r.json(); let v = null; try { v = JSON.parse(dec(j.content || "")); } catch (e) {} return {sha: j.sha, v}; };
  async function run() {
    if (!tok) return; if (busy) { again = true; return; } busy = true; say("Syncing…");
    try {
      for (let i = 0; i < 3; i++) {
        const f = await get("progress-v3.json"); sha = f && f.sha;
        if (!f) { const o = await get("progress.json"); if (o && o.v && o.v.days) fromV2(o.v.days); }
        const m = merge(f && f.v); if (m.changed || !f) { saveLocal(); if (m.changed) paintAll(); }
        if (!m.ahead) break;
        const r = await call("progress-v3.json", {message: "Update progress", content: enc(JSON.stringify({v: 3, c: S.c, n: S.n})), ...(sha ? {sha} : {})});
        if (r.ok) break; if (r.status !== 409 && r.status !== 422) throw r;
      }
      last = Date.now(); say("Synced");
    } catch (e) { say([401, 403, 404].includes(e.status) ? "Sync stopped: GitHub refused the token" : "Offline, saved in this browser"); }
    busy = false; if (again) { again = false; run(); }
  }
  sync = () => { if (!tok) return; clearTimeout(h); h = setTimeout(() => { h = 0; run(); }, 2500); };
  const show = () => {
    $("sd-off").hidden = !!tok; $("sd-on").hidden = !tok; $("sderr").textContent = ""; $("tok").value = "";
    $("sdlast").textContent = last ? `Last synced at ${new Date(last).toLocaleTimeString([], {hour: "numeric", minute: "2-digit"})}.` : "";
    $("syncbtn").lastElementChild.hidden = !!tok;
  };
  $("syncbtn").hidden = false; show();
  $("syncbtn").addEventListener("click", () => { show(); $("sd").showModal(); });
  $("sd").addEventListener("click", e => { if (e.target === $("sd") || e.target.closest("[data-close]")) $("sd").close(); });
  $("tokgo").addEventListener("click", async () => {
    const t = $("tok").value.trim(); if (!t) { $("sderr").textContent = "Paste the token first."; return; }
    $("tokgo").disabled = true; $("sderr").textContent = "Checking…";
    try {
      const r = await call("progress.json", null, t);
      if (r.status === 401) $("sderr").textContent = "GitHub says that token isn't valid. Copy it again.";
      else if (r.status === 403 || r.status === 404) $("sderr").textContent = "That token can't open interview-roadmap-data. Check steps 2 and 3.";
      else if (!r.ok) $("sderr").textContent = `GitHub answered ${r.status}. Try again in a minute.`;
      else { tok = t; try { localStorage.setItem(K, t); } catch (e) {} $("sd").close(); show(); run(); }
    } catch (e) { $("sderr").textContent = "Couldn't reach GitHub. Check your connection."; }
    $("tokgo").disabled = false;
  });
  $("syncnow").addEventListener("click", async () => { await run(); show(); });
  $("tokoff").addEventListener("click", () => { tok = sha = null; try { localStorage.removeItem(K); } catch (e) {} $("sd").close(); show(); say("Saved in this browser"); });
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible") run(); else if (h) { clearTimeout(h); h = 0; run(); } });
  setInterval(() => { if (document.visibilityState === "visible") run(); }, 9e4);
  run();
}

/* ---------- start ---------- */
const hot = window.claude?.hot;
hot?.snapshot?.(() => ({cur, tr: G.tr, sel: G.sel, vt: VT, kt: KT, q: $("q").value, kq: $("kq").value}));
meters(); strip(); route(); center(); addEventListener("load", center);
hot?.ready?.(d => { if (!d || d.cur === undefined) return; cur = d.cur; G.tr = d.tr; G.sel = d.sel; VT = d.vt; KT = d.kt; $("q").value = d.q || ""; $("kq").value = d.kq || ""; paintAll(); });
if (IN_CLAUDE) claudeStore().catch(() => {}); else githubStore();
}
