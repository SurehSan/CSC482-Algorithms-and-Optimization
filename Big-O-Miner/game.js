/* Big-O Miner engine. Data comes from q1.js, q2.js, q3.js (window.STAGES). */
{
const S = window.STAGES;
const KEY = 'bigOMiner.v1';
const COLS = 10, ROWS = 5;
const $ = id => document.getElementById(id);
const M = $('modal'), M2 = $('modal2');
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- stage colours: a crystal hue per stratum, warm at the surface, violet at the core ---------- */
S.forEach((s, i) => {
  const h = Math.round(42 + (i / (S.length - 1)) * 282) % 360;
  s.color = s.boss ? '#ff4fa8' : `hsl(${h} 85% 62%)`;
  s.idx = i;
  s.mult = +(1 + 0.1 * i).toFixed(2);
  s.est = Math.round(s.q.length * 1.15 + 2);
});

/* ---------- save ---------- */
/* save.runs holds every stage in progress, keyed by stage index (mined ores, hearts, combo, board layout),
   so any number of stages can be left partway and resumed later. */
const fresh = sound => ({ xp: 0, stars: S.map(() => 0), skipTo: 0, unlockAll: false, sound, runs: {} });
const okRun = r => r && S[r.i] && Array.isArray(r.ores) && r.ores.length === S[r.i].q.length && r.hearts > 0;
let save = fresh(true);
function clean(got) {
  const s = fresh(true);
  if (!got || typeof got !== 'object') return s;
  s.xp = Math.max(0, Math.round(+got.xp) || 0);
  s.stars = S.map((_, i) => Math.min(3, Math.max(0, +(got.stars || [])[i] || 0)));
  s.skipTo = Math.max(0, +got.skipTo || 0);
  s.unlockAll = !!got.unlockAll;
  s.sound = got.sound !== false;
  if (got.runs && typeof got.runs === 'object') for (const r of Object.values(got.runs)) if (okRun(r)) s.runs[r.i] = r;
  if (okRun(got.run) && !s.runs[got.run.i]) s.runs[got.run.i] = got.run; /* older saves kept a single run */
  return s;
}
function load(hot) {
  let got = null;
  try { const raw = localStorage.getItem(KEY); if (raw) got = JSON.parse(raw); } catch (e) { got = null; }
  if (!got && hot && hot.save) got = hot.save;
  save = clean(got);
}
function persist() { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch (e) { /* storage unavailable */ } }
function saveRun() {
  if (!run || run.over) return;
  const r = run;
  save.runs[r.i] = { i: r.i, hearts: r.hearts, max: r.max, streak: r.streak, xp: r.xp, lost: r.lost, replay: r.replay, ores: r.ores.map(o => ({ k: o.k, slot: o.slot, state: o.state })), junk: r.junk };
  persist();
}
function dropRun(i) { delete save.runs[i]; persist(); }

/* save file: download / load, so progress survives clearing the browser or switching browsers */
function localDate() { const d = new Date(), p = n => String(n).padStart(2, '0'); return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`; }
function downloadSave() {
  try {
    const blob = new Blob([JSON.stringify({ game: 'big-o-miner', version: 1, savedOn: new Date().toLocaleString(), save }, null, 1)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = `big-o-miner-save-${localDate()}.json`;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  } catch (e) { dialog('<h2>Download failed</h2><p>This browser blocked the download.</p><div class="acts"><button class="btn gold" data-act="ok">OK</button></div>'); }
}
function loadSaveFile(file) {
  const rd = new FileReader();
  rd.onload = async () => {
    let data = null;
    try { data = JSON.parse(rd.result); } catch (e) { data = null; }
    if (!data || data.game !== 'big-o-miner' || !data.save) {
      dialog('<h2>Not a save file</h2><p>That file is not a Big-O Miner save. Pick the .json file you downloaded with "Download save file".</p><div class="acts"><button class="btn gold" data-act="ok">OK</button></div>');
      return;
    }
    const inc = clean(data.save), a = levelOf(save.xp).L, b = levelOf(inc.xp).L;
    const ok = await confirmBox('Load this save?', `Your current progress (Lv ${a}, ${save.xp} XP) will be replaced by the file's progress (Lv ${b}, ${inc.xp} XP, ${inc.stars.filter(x => x).length} stages cleared${data.savedOn ? ', saved ' + String(data.savedOn).replace(/[<>&]/g, '') : ''}).`, 'Load save');
    if (ok) { save = inc; save.sound = save.sound !== false; persist(); run = null; renderHome(); }
  };
  rd.readAsText(file);
}
if (window.claude && window.claude.hot && window.claude.hot.snapshot) window.claude.hot.snapshot(() => ({ save }));

/* ---------- levels, ranks, pickaxes ---------- */
const RANKS = ['Brute Force', 'Factorial', 'Exponential', 'Cubic', 'Quadratic', 'Linearithmic', 'Linear', 'Square Root', 'Logarithmic', 'Constant Time', 'Greedy Choice', 'Memoizer', 'Relaxer', 'Held–Karp', 'Certificate', 'P vs NP'];
const PICKS = [
  { n: 'Wooden Loop Pick', lv: 1, c: '#c97b3c', hits: 3 },
  { n: 'Stone Recursion Pick', lv: 3, c: '#b8b0a8', hits: 3 },
  { n: 'Iron Divider Pick', lv: 5, c: '#7fb2ff', hits: 2 },
  { n: 'Gold Greedy Pick', lv: 8, c: '#f6c64a', hits: 2 },
  { n: 'Diamond DP Pick', lv: 11, c: '#7ff0ff', hits: 1 },
  { n: 'Oracle Pick', lv: 14, c: '#ff4fa8', hits: 1 }
];
const need = L => 50 + 30 * L;
function levelOf(xp) {
  let L = 1, acc = 0;
  while (xp >= acc + need(L)) { acc += need(L); L++; }
  return { L, into: xp - acc, need: need(L) };
}
const rankOf = L => RANKS[Math.min(L, RANKS.length) - 1];
const pickOf = L => PICKS.filter(p => p.lv <= L).pop();

function botSVG(pc) {
  return `<svg viewBox="0 0 64 64" aria-hidden="true"><ellipse cx="30" cy="60" rx="16" ry="3" fill="#000" opacity=".35"/>
  <rect x="16" y="36" width="28" height="20" rx="5" fill="#8a7a96"/><rect x="16" y="50" width="28" height="6" rx="3" fill="#5c4d68"/>
  <rect x="20" y="40" width="9" height="6" rx="2" fill="#2a2030"/><circle cx="37" cy="43" r="2.5" fill="#f6c64a"/>
  <rect x="14" y="14" width="32" height="24" rx="8" fill="#c9bcd2"/><rect x="14" y="30" width="32" height="8" rx="4" fill="#9f90ab"/>
  <path d="M12 18 Q30 2 48 18 Z" fill="#f6c64a"/><rect x="10" y="16" width="40" height="5" rx="2.5" fill="#d9a92f"/><circle cx="30" cy="11" r="3.5" fill="#fff7c2"/>
  <rect x="19" y="23" width="22" height="9" rx="4" fill="#1b1420"/><circle cx="25" cy="27.5" r="2.4" fill="#7ff0ff"/><circle cx="35" cy="27.5" r="2.4" fill="#7ff0ff"/>
  <g class="pick"><rect x="40" y="18" width="4" height="30" rx="2" fill="#8b5a2b" transform="rotate(30 42 33)"/><path d="M38 14 Q50 8 60 16 Q50 13 42 20 Z" fill="${pc}"/></g></svg>`;
}
const pickIcon = c => `<svg viewBox="0 0 26 26" aria-hidden="true"><rect x="11" y="6" width="3" height="18" rx="1.5" fill="#8b5a2b" transform="rotate(35 12.5 15)"/><path d="M3 9 Q13 0 24 7 Q14 5 6 12Z" fill="${c}"/></svg>`;
const starStr = n => '★'.repeat(n) + `<span class="e">${'★'.repeat(3 - n)}</span>`;
const heartStr = (h, m) => '♥'.repeat(Math.max(h, 0)) + `<span class="e">${'♥'.repeat(Math.max(m - h, 0))}</span>`;
const typeTag = t => ({ mc: 'MC', fill: 'FILL', trace: 'TRACE' })[t];

/* ---------- sound ---------- */
let actx = null;
function tone(f, d, type = 'square', g = 0.06, when = 0) {
  if (!save.sound) return;
  try {
    actx = actx || new (window.AudioContext || window.webkitAudioContext)();
    const t = actx.currentTime + when, o = actx.createOscillator(), v = actx.createGain();
    o.type = type; o.frequency.setValueAtTime(f, t);
    v.gain.setValueAtTime(g, t); v.gain.exponentialRampToValueAtTime(0.0001, t + d);
    o.connect(v).connect(actx.destination); o.start(t); o.stop(t + d + 0.02);
  } catch (e) { /* audio refused */ }
}
const SFX = {
  thunk: () => tone(110, 0.08, 'triangle', 0.09),
  crunch: () => { tone(180, 0.06, 'sawtooth', 0.05); tone(90, 0.1, 'square', 0.04, 0.03); },
  coin: () => { tone(988, 0.07); tone(1319, 0.12, 'square', 0.05, 0.07); },
  right: () => [523, 659, 784].forEach((f, i) => tone(f, 0.12, 'triangle', 0.08, i * 0.07)),
  wrong: () => tone(98, 0.3, 'sawtooth', 0.07),
  tick: () => tone(1400, 0.03, 'square', 0.03),
  level: () => [523, 659, 784, 1047, 1319].forEach((f, i) => tone(f, 0.12, 'square', 0.05, i * 0.08)),
  clear: () => [392, 523, 659, 784, 659, 1047].forEach((f, i) => tone(f, 0.16, 'triangle', 0.08, i * 0.11)),
  fail: () => [440, 370, 311, 247, 196].forEach((f, i) => tone(f, 0.18, 'sawtooth', 0.05, i * 0.12))
};

/* ---------- answer checking ---------- */
const SUP = { '⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4', '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9', 'ⁿ': 'n', '₀': '0', '₁': '1', '₂': '2', '₃': '3', '₄': '4', '₅': '5', '₆': '6', '₇': '7', '₈': '8', '₉': '9' };
const base = s => String(s).toLowerCase().replace(/[“”"'‘’`]/g, '').replace(/[–—−]/g, '-').trim();
function normTxt(s) {
  s = base(s).replace(/^(the|a|an)\s+(?=[a-z]{2})/, '');
  return (s.match(/[a-z0-9.√]+/g) || []).map(t => t.replace(/\.0+$/, '')).join('');
}
function tokSigned(s) {
  s = base(s).replace(/∞/g, 'inf');
  return (s.match(/-?[a-z0-9.]+/g) || []).map(t => t.replace(/\.0+$/, '').replace(/^-(?=[a-z])/, ''));
}
function normCx(s) {
  s = base(s).replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ₀₁₂₃₄₅₆₇₈₉]/g, c => (/[²³⁴⁵⁶⁷⁸⁹ⁿ⁰¹]/.test(c) ? '^' : '_') + SUP[c]);
  s = s.replace(/^t\s*\(\s*n\s*\)\s*=\s*/, '');
  s = s.replace(/^(big\s*-?\s*o|o|θ|ω|theta|omega)\s*\((.*)\)\s*$/, '$2');
  s = s.replace(/sqrt/g, '√').replace(/lg/g, 'log').replace(/\bln\b/g, 'log');
  s = s.replace(/log\s*_?\s*2(?=\s*[a-z(√0-9])/g, 'log');
  return s.replace(/[\s()[\]{}^*·×_]/g, '');
}
function parseNum(s) {
  s = String(s).trim().replace(/,/g, '').replace(/[−–]/g, '-');
  let m;
  if ((m = s.match(/^(-?\d+)\s+(\d+)\/(\d+)$/))) return +m[1] + (+m[1] < 0 ? -1 : 1) * m[2] / m[3];
  if ((m = s.match(/^(-?\d*\.?\d+)\s*\/\s*(\d*\.?\d+)$/))) return m[1] / m[2];
  if (/^-?\d*\.?\d+$/.test(s)) return +s;
  return NaN;
}
function boxOK(input, answers, mode) {
  const alts = Array.isArray(answers) ? answers : [answers];
  return alts.some(a => {
    if (mode === 'num') { const x = parseNum(input), y = parseNum(a); return !isNaN(x) && Math.abs(x - y) <= Math.max(0.011, Math.abs(y) * 0.001); }
    if (mode === 'cx') return normCx(input) === normCx(a);
    if (mode === 'sn') return tokSigned(input).join(' ') === tokSigned(a).join(' ');
    if (mode === 'set') return tokSigned(input).sort().join(' ') === tokSigned(a).sort().join(' ');
    return normTxt(input) === normTxt(a);
  });
}
const firstAns = a => Array.isArray(a) ? a[0] : a;

/* ---------- modal helpers ---------- */
let keyFn = null, key2 = null;
function show(el, html, cls = '') {
  el.innerHTML = `<div class="panel ${cls}">${html}</div>`;
  el.classList.remove('hidden');
  const f = el.querySelector('[data-focus]') || el.querySelector('.btn.gold') || el.querySelector('button');
  if (f) setTimeout(() => f.focus(), 30);
  return el.firstElementChild;
}
function hide(el) { el.classList.add('hidden'); el.innerHTML = ''; if (el === M) keyFn = null; else key2 = null; }
function dialog(html, cls) {
  return new Promise(res => {
    const p = show(M, html, cls);
    const done = v => { hide(M); res(v); };
    p.querySelectorAll('[data-act]').forEach(b => b.addEventListener('click', () => done(b.dataset.act)));
    keyFn = e => { if (e.key === 'Enter') { const g = p.querySelector('.btn.gold'); if (g && document.activeElement.tagName !== 'BUTTON') { e.preventDefault(); g.click(); } } else if (e.key === 'Escape') { const c = p.querySelector('[data-act="cancel"]'); if (c) c.click(); } };
  });
}
const confirmBox = (title, text, ok) => dialog(`<h2>${title}</h2><p>${text}</p><div class="acts"><button class="btn" data-act="cancel">Cancel</button><button class="btn gold" data-act="ok">${ok}</button></div>`).then(v => v === 'ok');
document.addEventListener('keydown', e => { if (key2 && !M2.classList.contains('hidden')) key2(e); else if (keyFn && !M.classList.contains('hidden')) keyFn(e); });

/* ---------- unlocking ---------- */
const unlocked = i => i === 0 || save.unlockAll || save.skipTo >= i || save.stars[i - 1] > 0;

/* ---------- home ---------- */
function renderHome() {
  $('stage').classList.add('hidden'); $('home').classList.remove('hidden');
  const lv = levelOf(save.xp), pick = pickOf(lv.L);
  const cleared = save.stars.filter(x => x > 0).length, stars = save.stars.reduce((a, b) => a + b, 0);
  const shifts = [1, 2, 3].map(sh => {
    const st = S.filter(s => s.shift === sh);
    const done = st.filter(s => save.stars[s.idx] > 0).length;
    const mins = st.reduce((a, s) => a + s.est, 0), q = st.reduce((a, s) => a + s.q.length, 0);
    return { sh, st, done, mins, q };
  });
  $('player').innerHTML = `
    <div class="pc">${botSVG(pick.c)}<div><div class="lv">Lv ${lv.L}</div><div class="rank">${rankOf(lv.L)}</div></div></div>
    <div class="bar"><i style="width:${(100 * lv.into / lv.need).toFixed(1)}%"></i></div>
    <div class="small">${lv.into} / ${lv.need} XP to Lv ${lv.L + 1}</div>
    <div class="totals"><div><b>${cleared}/${S.length}</b><span class="small">cleared</span></div><div><b>${stars}/${S.length * 3}</b><span class="small">stars</span></div><div><b>${save.xp}</b><span class="small">total XP</span></div></div>
    <h3 style="font-family:var(--px);font-weight:500;margin:4px 0">Pickaxes</h3>
    <ul class="picks">${PICKS.map(p => `<li class="${p === pick ? 'on' : p.lv > lv.L ? 'off' : ''}">${pickIcon(p.c)}<span>${p.n}</span><span class="small" style="margin-left:auto">${p.lv > lv.L ? 'Lv ' + p.lv : p.hits + (p.hits > 1 ? ' hits' : ' hit')}</span></li>`).join('')}</ul>
    <div class="row"><button class="btn" id="bHelp">How to play</button><button class="btn" id="bSound">Sound: ${save.sound ? 'on' : 'off'}</button><button class="btn" id="bAll">${save.unlockAll ? 'All unlocked' : 'Unlock all'}</button><button class="btn ghost" id="bReset">Reset</button></div>
    <div class="row" style="margin-top:8px"><button class="btn" id="bSave">Download save file</button><button class="btn" id="bLoad">Load save file</button><input type="file" id="fLoad" accept=".json,application/json" class="hidden"></div>
    <p class="small" style="margin:6px 0 0">Progress saves automatically in this browser. Download a save file to back it up or move it to another browser.</p>
    <div class="plan">${shifts.map(s => `<div><b>Shift ${s.sh}</b> · stages ${s.st[0].idx + 1}–${s.st[s.st.length - 1].idx + 1} · ${s.q} ores · about ${s.mins} min<div class="bar" style="margin:6px 0 0"><i style="width:${100 * s.done / s.st.length}%"></i></div></div>`).join('')}</div>`;
  $('mini').innerHTML = `<span>Lv ${lv.L} · <span class="rank">${rankOf(lv.L)}</span> · ${save.xp} XP · ${cleared}/${S.length} cleared</span><a href="#player">Stats and settings</a>`;
  $('bHelp').onclick = help;
  $('bSound').onclick = () => { save.sound = !save.sound; persist(); renderHome(); SFX.coin(); };
  $('bAll').onclick = async () => { if (save.unlockAll) return; if (await confirmBox('Unlock all?', 'Opens every stage at once. Good for cramming one topic. Stars and XP are unchanged.', 'Unlock all')) { save.unlockAll = true; persist(); renderHome(); } };
  $('bReset').onclick = async () => { if (await confirmBox('Reset progress?', 'This wipes XP, levels, stars, skips, Unlock all and any stage in progress. Your sound setting is kept. Download a save file first if you might want it back.', 'Reset')) { save = fresh(save.sound); persist(); renderHome(); } };
  $('bSave').onclick = downloadSave;
  $('bLoad').onclick = () => $('fLoad').click();
  $('fLoad').onchange = e => { const f = e.target.files[0]; e.target.value = ''; if (f) loadSaveFile(f); };

  const nextI = S.findIndex((s, i) => unlocked(i) && !save.stars[i]);
  $('floors').innerHTML = shifts.map(s => `
    <div class="shift"><b>Shift ${s.sh}</b><span>${s.done}/${s.st.length} cleared · about ${s.mins} min</span></div>
    ${s.st.map(st => {
      const i = st.idx, un = unlocked(i), R = save.runs[i];
      const prog = R ? `<br><span class="prog">IN PROGRESS · ${R.ores.filter(o => o.state === 'mined').length}/${R.ores.length} · <span class="hearts">${heartStr(R.hearts, R.max)}</span></span>` : '';
      return `<button class="floor ${un ? '' : 'locked'} ${i === nextI ? 'next' : ''} ${R ? 'going' : ''}" style="--c:${st.color}" data-i="${i}">
        <span class="cls">${st.cls}</span>
        <span><span class="nm">${i + 1}. ${st.name}${st.boss ? ' (boss)' : ''}</span><br><span class="tp">${st.topic}</span></span>
        <span class="meta">${un ? `<span class="stars">${starStr(save.stars[i])}</span>` : 'LOCKED · skip?'}<br>${st.q.length} ores · ~${st.est} min${prog}</span>
      </button>`;
    }).join('')}`).join('');
  $('floors').querySelectorAll('.floor').forEach(b => b.onclick = async () => {
    const i = +b.dataset.i;
    if (save.runs[i]) { resumeStage(i); return; }
    if (!unlocked(i)) {
      if (!(await confirmBox(`Skip ahead to ${S[i].name}?`, 'This unlocks that stage and every stage above it. Skipped stages get no stars until you clear them.', 'Skip ahead'))) return;
      save.skipTo = Math.max(save.skipTo, i); persist();
    }
    startStage(i);
  });
}

function help() {
  dialog(`<h2>How to play</h2>
  <ol class="sheet">
    <li>Pick an unlocked stage in the shaft. Each stage is one syllabus topic; deeper stages are later material and pay more XP.</li>
    <li>Read the data sheet, then click a glowing ore (or its numbered button). Each ore is one question: <b>MC</b> (pick one, keys 1–9), <b>FILL</b> (type the term or value) or <b>TRACE</b> (type each step's result; most have a step-by-step replay).</li>
    <li>Right on the first swing: XP and your combo grows (+×0.25 each, up to ×3). Wrong: lose a heart, combo resets, and the ore turns red. Retry it any time for half XP.</li>
    <li>Mine every ore to clear: ★★★ with no hearts lost, ★★ with one, ★ with more. Run out of hearts and the process is killed (time limit exceeded); XP you earned stays.</li>
    <li>Typed answers are checked loosely: case, spaces, commas, quotes and Θ( )/O( ) wrappers are ignored. For complexity, n^2, n² and n2 all match; n log n matches nlogn and n lg n.</li>
    <li>XP = base × stage multiplier × combo × retry (×0.5) × replay (×0.5 once a stage has a star). Clear bonus = (40 + 20 × stars) × stage multiplier.</li>
    <li>Plan: Shift 1 is stages 1–5, Shift 2 is 6–11, Shift 3 is 12–17. Progress saves in this browser after every answer, including every stage you are partway through: press Shaft or just close the tab, and clicking that stage again picks up where you left off. You can have several stages in progress at once; Restart in a stage wipes only that stage's board. Use Download save file to back up your progress or move it to another browser.</li>
  </ol><div class="acts"><button class="btn gold" data-act="ok">Got it</button></div>`);
}

/* ---------- stage run ---------- */
let run = null;
function startStage(i) {
  const st = S[i];
  const slots = [...Array(COLS * ROWS).keys()].sort(() => Math.random() - 0.5);
  run = {
    i, st, hearts: st.hearts || 4, max: st.hearts || 4, streak: 0, xp: 0, lost: 0,
    replay: save.stars[i] > 0,
    ores: st.q.map((q, k) => ({ k, slot: slots[k], state: 'fresh' })),
    junk: {}, botSlot: null, over: false
  };
  for (let s = 0; s < COLS * ROWS; s++) if (!run.ores.some(o => o.slot === s)) run.junk[s] = 0;
  saveRun();
  $('home').classList.add('hidden'); $('stage').classList.remove('hidden');
  window.scrollTo(0, 0);
  renderStage();
  openSheet();
}
function resumeStage(i) {
  const R = save.runs[i]; if (!R) return;
  run = { i: R.i, st: S[R.i], hearts: R.hearts, max: R.max, streak: R.streak || 0, xp: R.xp || 0, lost: R.lost || 0, replay: !!R.replay,
    ores: R.ores.map(o => ({ k: o.k, slot: o.slot, state: o.state })), junk: R.junk || {}, botSlot: null, over: false };
  $('home').classList.add('hidden'); $('stage').classList.remove('hidden');
  window.scrollTo(0, 0);
  renderStage();
}
function renderHUD() {
  const r = run, mined = r.ores.filter(o => o.state === 'mined').length;
  const combo = r.streak > 0 ? Math.min(3, 1 + 0.25 * (r.streak - 1)) : 1;
  $('hud').innerHTML = `
    <button class="btn" id="hShaft">Shaft</button>
    <div class="title"><b style="color:${r.st.color}">${r.i + 1}. ${r.st.name}</b><span>${r.st.topic}${r.replay ? ' · replay (half XP)' : ''}</span></div>
    <span class="stat hearts" aria-label="hearts">${heartStr(r.hearts, r.max)}</span>
    <span class="stat">ORE ${mined}/${r.ores.length}</span>
    <span class="stat">COMBO ×${combo.toFixed(2)}</span>
    <span class="stat" style="color:var(--gold)">+${r.xp} XP</span>
    <button class="btn" id="hSheet">Data sheet</button>
    <button class="btn" id="hRestart">Restart</button>
    ${r.st.boss ? '' : '<button class="btn" id="hSkip">Skip stage</button>'}`;
  $('hShaft').onclick = () => { saveRun(); run = null; renderHome(); };
  $('hSheet').onclick = openSheet;
  $('hRestart').onclick = async () => { if (await confirmBox('Restart this stage?', 'Every ore goes back to unmined and your hearts refill. XP you already earned stays.', 'Restart')) { run.over = true; dropRun(run.i); startStage(run.i); } };
  if ($('hSkip')) $('hSkip').onclick = async () => { if (await confirmBox('Skip this stage?', 'You move on to the next stage. This one keeps no stars until you clear it.', 'Skip')) skipNext(); };
}
function renderStage() {
  const r = run;
  renderHUD();
  document.documentElement.style.setProperty('--c', r.st.color);
  let html = '<div class="rail" id="rail"></div>';
  for (let s = 0; s < COLS * ROWS; s++) {
    const o = r.ores.find(x => x.slot === s);
    if (o) {
      const cls = o.state === 'mined' ? 'mined' : 'ore' + (o.state === 'miss' ? ' miss' : '');
      html += `<button class="chip ${cls}" data-s="${s}" style="--c:${r.st.color}" aria-label="Ore ${o.k + 1}${o.state === 'mined' ? ', mined' : ''}">${o.state === 'mined' ? '' : `<svg><use href="#gem"/></svg><span class="n">${o.k + 1}</span>`}</button>`;
    } else if (r.junk[s] === -1) html += `<button class="chip empty" data-s="${s}" aria-label="empty socket" tabindex="-1"></button>`;
    else html += `<button class="chip junk" data-s="${s}" data-h="${r.junk[s]}" aria-label="junk rock" tabindex="-1"></button>`;
  }
  $('board').innerHTML = html;
  $('board').querySelectorAll('.chip').forEach(c => c.onclick = () => hitChip(+c.dataset.s));
  $('orebtns').innerHTML = r.ores.map(o => `<button class="ob ${o.state}" data-k="${o.k}" style="--c:${r.st.color}" ${o.state === 'mined' ? 'disabled' : ''}>${o.k + 1}<span class="tagt">${typeTag(r.st.q[o.k].t)}</span></button>`).join('');
  $('orebtns').querySelectorAll('.ob').forEach(b => b.onclick = () => { const o = r.ores[+b.dataset.k]; hitChip(o.slot); });
  const pick = pickOf(levelOf(save.xp).L);
  $('bot').innerHTML = botSVG(pick.c);
  placeBot(r.botSlot);
}
function chipEl(s) { return $('board').querySelector(`[data-s="${s}"]`); }
function placeBot(s) {
  const bot = $('bot'), box = $('boardbox').getBoundingClientRect();
  if (s == null) { bot.style.transform = `translate(${box.width / 2 - bot.offsetWidth / 2}px, 8px)`; return; }
  const c = chipEl(s); if (!c) return;
  const r = c.getBoundingClientRect();
  bot.style.transform = `translate(${r.left - box.left + r.width / 2 - bot.offsetWidth * 0.2}px, ${r.top - box.top - bot.offsetHeight * 0.75}px)`;
}
function particles(s, color, n) {
  if (reduce) n = Math.min(n, 3);
  const c = chipEl(s); if (!c) return;
  const box = $('boardbox').getBoundingClientRect(), r = c.getBoundingClientRect();
  for (let k = 0; k < n; k++) {
    const p = document.createElement('i');
    p.className = 'part';
    p.style.cssText = `left:${r.left - box.left + r.width / 2}px;top:${r.top - box.top + r.height / 2}px;background:${color};--dx:${(Math.random() - 0.5) * 120}px;--dy:${(Math.random() - 0.8) * 110}px`;
    $('boardbox').appendChild(p); setTimeout(() => p.remove(), 750);
  }
}
function floatText(s, text) {
  const c = chipEl(s); if (!c) return;
  const box = $('boardbox').getBoundingClientRect(), r = c.getBoundingClientRect();
  const f = document.createElement('div'); f.className = 'float'; f.textContent = text;
  f.style.left = (r.left - box.left) + 'px'; f.style.top = (r.top - box.top) + 'px';
  $('boardbox').appendChild(f); setTimeout(() => f.remove(), 1150);
}
function hitChip(s) {
  if (!run || run.over || !M.classList.contains('hidden')) return;
  run.botSlot = s; placeBot(s);
  const bot = $('bot'); bot.classList.remove('swing'); void bot.offsetWidth; bot.classList.add('swing');
  SFX.thunk();
  const o = run.ores.find(x => x.slot === s);
  if (o) { if (o.state !== 'mined') setTimeout(() => openQuestion(o), reduce ? 0 : 260); return; }
  if (run.junk[s] === -1) return;
  run.junk[s]++;
  const hits = pickOf(levelOf(save.xp).L).hits;
  particles(s, '#8a7a96', 4);
  if (run.junk[s] >= hits) { run.junk[s] = -1; SFX.crunch(); particles(s, '#b9aec0', 8); saveRun(); }
  const c = chipEl(s);
  if (run.junk[s] === -1) { c.className = 'chip empty'; c.removeAttribute('data-h'); } else c.dataset.h = run.junk[s];
}

function openSheet() {
  const st = run.st;
  dialog(`<h2 style="color:${st.color}">${st.idx + 1}. ${st.name}</h2>
    <div class="small">${st.cls} stratum · ${st.topic} · ${st.q.length} ores · ${run.max} hearts · about ${st.est} min · XP ×${st.mult}</div>
    <h3>Data sheet</h3><ul class="sheet">${st.sheet.map(b => `<li>${b}</li>`).join('')}</ul>
    <div class="acts"><button class="btn gold" data-act="ok">Start mining</button></div>`);
}

/* ---------- questions ---------- */
function shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
function openQuestion(o) {
  const q = run.st.q[o.k], st = run.st;
  const opts = q.t === 'mc' ? shuffle(q.o.map((text, idx) => ({ text, ok: idx === 0 }))) : null;
  let sel = -1, answered = false;
  const p = show(M, `
    <div class="qh"><span>Ore ${o.k + 1}</span><span class="tagt" style="--c:${st.color}">${typeTag(q.t)}</span><span class="hearts">${heartStr(run.hearts, run.max)}</span>${o.state === 'miss' ? '<span class="small">retry: half XP</span>' : ''}<button class="btn ghost" data-x style="margin-left:auto;min-height:36px;padding:4px 10px" aria-label="Close">Close</button></div>
    <div class="src">From: ${q.src || 'New'}</div>
    <div class="qtext">${q.q}</div>
    ${opts ? `<div class="opts">${opts.map((x, i) => `<button class="opt" data-i="${i}"><span class="k">${i + 1}</span><span>${x.text}</span></button>`).join('')}</div>`
      : `<div class="boxes">${q.b.map((b, i) => `<div><label for="bx${i}">${b[0]}</label><input id="bx${i}" autocomplete="off" autocapitalize="off" spellcheck="false" ${i === 0 ? 'data-focus' : ''}></div>`).join('')}</div>`}
    <div class="warn" id="warn"></div>
    <div id="res"></div>
    <div class="acts" id="qacts"><button class="btn gold" id="mine">Mine it</button></div>`);
  const pickOpt = i => { if (answered) return; sel = i; p.querySelectorAll('.opt').forEach((b, j) => b.classList.toggle('sel', j === i)); };
  p.querySelectorAll('.opt').forEach(b => b.onclick = () => pickOpt(+b.dataset.i));
  p.querySelector('[data-x]').onclick = () => { if (!answered) hide(M); };
  const submit = () => {
    if (answered) return;
    let ok;
    if (opts) {
      if (sel < 0) { $('warn').textContent = 'Pick an answer first.'; return; }
      ok = opts[sel].ok;
    } else {
      const vals = q.b.map((_, i) => $('bx' + i).value);
      if (vals.some(v => !v.trim())) { $('warn').textContent = 'Fill every box first.'; return; }
      const res = q.b.map((b, i) => boxOK(vals[i], b[1], b[2] || 'txt'));
      ok = res.every(Boolean);
      q.b.forEach((b, i) => {
        const inp = $('bx' + i); inp.readOnly = true; inp.classList.add(res[i] ? 'right' : 'wrong');
        if (!res[i]) inp.insertAdjacentHTML('afterend', `<div class="fix">Answer: ${firstAns(b[1])}</div>`);
      });
    }
    answered = true; $('warn').textContent = '';
    if (opts) p.querySelectorAll('.opt').forEach((b, j) => { if (opts[j].ok) b.classList.add('right'); else if (j === sel) b.classList.add('wrong'); });
    const out = grade(o, q, ok);
    $('res').innerHTML = `<div class="verdict ${ok ? 'ok' : 'no'}">${ok ? `Cracked! +${out.xp} XP` : 'Miss · −1 heart'}</div><div class="ex">${q.ex}</div>`;
    $('qacts').innerHTML = `${q.rp ? '<button class="btn" id="rpb">Replay step by step</button>' : ''}<button class="btn gold" id="cont">Continue</button>`;
    if (q.rp) $('rpb').onclick = () => replay(q);
    $('cont').onclick = () => { hide(M); after(out); };
    $('cont').focus();
  };
  $('mine').onclick = submit;
  keyFn = e => {
    if (e.key === 'Enter') { if (document.activeElement.matches('#rpb, [data-x]')) return; e.preventDefault(); if (answered) $('cont').click(); else submit(); }
    else if (e.key === 'Escape' && !answered) hide(M);
    else if (opts && /^[1-9]$/.test(e.key) && document.activeElement.tagName !== 'INPUT') pickOpt(+e.key - 1 < opts.length ? +e.key - 1 : sel);
  };
}
function grade(o, q, ok) {
  const r = run, lvBefore = levelOf(save.xp).L;
  let xp = 0;
  if (ok) {
    const bx = q.t === 'mc' ? 10 : Math.min(30, 10 + 4 * q.b.length);
    let combo = 1, retry = 1;
    if (o.state === 'miss') { retry = 0.5; r.streak = 0; } else { r.streak++; combo = Math.min(3, 1 + 0.25 * (r.streak - 1)); }
    xp = Math.max(1, Math.round(bx * r.st.mult * combo * retry * (r.replay ? 0.5 : 1)));
    o.state = 'mined'; r.xp += xp; save.xp += xp; saveRun();
    SFX.right(); setTimeout(SFX.coin, 250);
  } else {
    o.state = 'miss'; r.hearts--; r.lost++; r.streak = 0; saveRun();
    SFX.wrong();
    if (!reduce) { const b = $('boardbox'); b.classList.remove('shake'); void b.offsetWidth; b.classList.add('shake'); }
  }
  return { ok, xp, slot: o.slot, lvUp: levelOf(save.xp).L > lvBefore ? levelOf(save.xp).L : 0 };
}
async function after(out) {
  renderStage();
  if (out.ok) { particles(out.slot, run.st.color, 14); particles(out.slot, '#f6c64a', 6); floatText(out.slot, `+${out.xp} XP`); SFX.crunch(); }
  if (out.lvUp) await levelUp(out.lvUp);
  if (run.ores.every(o => o.state === 'mined')) return clearStage();
  if (run.hearts <= 0) return failStage();
}
async function levelUp(L) {
  SFX.level();
  const p = pickOf(L), newPick = p.lv === L;
  await dialog(`<div class="center"><h2>Level up! Lv ${L}</h2><p class="rank" style="font-size:22px">${rankOf(L)}</p>
    ${newPick ? `<p>${pickIcon(p.c).replace('<svg', '<svg width="44" height="44"')}<br>New pickaxe: <b>${p.n}</b> (${p.hits} ${p.hits > 1 ? 'hits' : 'hit'} to break junk)</p>` : ''}
    <p class="small">${levelOf(save.xp).need - levelOf(save.xp).into} XP to Lv ${L + 1}</p></div>
    <div class="acts" style="justify-content:center"><button class="btn gold" data-act="ok">Keep digging</button></div>`);
  if (run) renderStage();
}
async function clearStage() {
  const r = run; r.over = true;
  const stars = r.lost === 0 ? 3 : r.lost === 1 ? 2 : 1;
  const bonus = Math.round((40 + 20 * stars) * r.st.mult * (r.replay ? 0.5 : 1));
  const lvBefore = levelOf(save.xp).L;
  save.xp += bonus; save.stars[r.i] = Math.max(save.stars[r.i], stars); delete save.runs[r.i]; persist();
  SFX.clear();
  const last = r.i === S.length - 1;
  const v = await dialog(`<div class="center"><h2>${r.st.boss ? 'Core cracked!' : 'Stratum cleared!'}</h2><div class="bigstars">${starStr(stars)}</div>
    <div class="tally"><span>Ore XP</span><span>${r.xp}</span><span>Clear bonus${r.replay ? ' (replay)' : ''}</span><span>${bonus}</span><span>Run total</span><span>${r.xp + bonus}</span><span>Hearts lost</span><span>${r.lost}</span></div>
    ${last ? '<p>You dug all the way through. Replay any stratum to raise its stars.</p>' : ''}</div>
    <div class="acts" style="justify-content:center"><button class="btn" data-act="home">Shaft</button><button class="btn" data-act="again">Replay</button>${last ? '' : '<button class="btn gold" data-act="next">Next stage</button>'}</div>`);
  const L = levelOf(save.xp).L;
  if (L > lvBefore) await levelUp(L);
  if (v === 'next') { if (save.runs[r.i + 1]) resumeStage(r.i + 1); else startStage(r.i + 1); } else if (v === 'again') startStage(r.i); else { run = null; renderHome(); }
}
async function failStage() {
  const r = run; r.over = true; dropRun(r.i); SFX.fail();
  const v = await dialog(`<div class="center"><h2 class="tle">TIME LIMIT EXCEEDED</h2><p>Process killed: out of hearts.</p><p class="small">You keep the ${r.xp} XP from this attempt. Missed ores show their answers, so a retry goes faster.</p></div>
    <div class="acts" style="justify-content:center"><button class="btn" data-act="home">Shaft</button>${r.st.boss ? '' : '<button class="btn" data-act="skip">Skip to next stage</button>'}<button class="btn gold" data-act="retry">Retry stage</button></div>`);
  if (v === 'retry') startStage(r.i); else if (v === 'skip') skipNext(); else { run = null; renderHome(); }
}
function skipNext() {
  /* the skipped stage keeps its saved progress (if any) so you can come back to it */
  const n = run.i + 1;
  if (!run.over) saveRun();
  run.over = true;
  if (n >= S.length) { run = null; renderHome(); return; }
  save.skipTo = Math.max(save.skipTo, n); persist();
  if (save.runs[n]) resumeStage(n); else startStage(n);
}

/* ---------- replay viewer ---------- */
function replay(q) {
  let k = 0, timer = null;
  const steps = q.rp;
  const p = show(M2, `<h2>Step by step</h2><div class="small" id="rpn"></div><p class="rp-note" id="rpnote"></p><pre class="rp-state" id="rpstate"></pre>
    <div class="acts"><button class="btn" id="rf" aria-label="First step">|&lt;</button><button class="btn" id="rb">&lt; Back</button><button class="btn gold" id="rs">Step &gt;</button><button class="btn" id="ra">Auto-play</button><button class="btn" id="rc">Close</button></div>`);
  const draw = () => { $('rpn').textContent = `Step ${k + 1}/${steps.length}`; $('rpnote').innerHTML = steps[k][0]; $('rpstate').innerHTML = steps[k][1] || ' '; };
  const go = d => { const nk = Math.max(0, Math.min(steps.length - 1, k + d)); if (nk !== k) { k = nk; SFX.tick(); draw(); } else if (timer && d > 0) stop(); };
  const stop = () => { clearInterval(timer); timer = null; $('ra').textContent = 'Auto-play'; };
  $('rf').onclick = () => { k = 0; draw(); };
  $('rb').onclick = () => go(-1);
  $('rs').onclick = () => go(1);
  $('ra').onclick = () => { if (timer) stop(); else { timer = setInterval(() => go(1), 1300); $('ra').textContent = 'Pause'; } };
  $('rc').onclick = () => { stop(); hide(M2); const c = $('cont'); if (c) c.focus(); };
  key2 = e => { if (e.key === 'ArrowRight') go(1); else if (e.key === 'ArrowLeft') go(-1); else if (e.key === 'Escape' || e.key === 'Enter') { e.preventDefault(); $('rc').click(); } };
  draw();
}

addEventListener('resize', () => { if (run) placeBot(run.botSlot); });

function start(hot) { load(hot); renderHome(); }
const hot = window.claude && window.claude.hot;
if (hot && hot.ready) hot.ready(start); else start(hot && hot.data ? hot.data : {});
}
