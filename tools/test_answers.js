// Loads the question bank and the answer checker from game.js; checks every answer passes its own box,
// and that common student phrasings are accepted / wrong ones rejected.
const fs = require('fs'), path = require('path');
const dir = process.argv[2];
global.window = {};
for (const f of ['q1.js', 'q2.js', 'q3.js']) eval(fs.readFileSync(path.join(dir, f), 'utf8'));
const src = fs.readFileSync(path.join(dir, 'game.js'), 'utf8');
const chk = src.slice(src.indexOf('/* ---------- answer checking'), src.indexOf('/* ---------- modal helpers'));
eval(chk + '; global.boxOK = boxOK; global.normCx = normCx; global.parseNum = parseNum;');

const S = window.STAGES;
let n = 0, bad = 0, counts = { mc: 0, fill: 0, trace: 0 }, rp = 0;
S.forEach((s, i) => s.q.forEach((q, k) => {
  n++; counts[q.t]++; if (q.rp) rp++;
  if (!q.ex || !q.q) { bad++; console.log('MISSING', i + 1, k + 1); }
  if (q.t === 'mc') { if (!q.o || q.o.length < 2) { bad++; console.log('MC opts', i + 1, k + 1); } return; }
  q.b.forEach(b => {
    const alts = Array.isArray(b[1]) ? b[1] : [b[1]];
    alts.forEach(a => { if (!boxOK(a, b[1], b[2] || 'txt')) { bad++; console.log('SELF-FAIL', i + 1, k + 1, b[0], a); } });
  });
}));
console.log(`stages ${S.length}, questions ${n}`, counts, 'with replay', rp, 'self-check failures', bad);
S.forEach((s, i) => console.log(i + 1, s.name, 'shift', s.shift, 'q', s.q.length));

const cases = [
  ['n log n', ['n log n', 'nlogn'], 'cx', true], ['O(n lg n)', ['n log n'], 'cx', true], ['Θ(n log(n))', ['n log n'], 'cx', true],
  ['n^2', ['n²'], 'cx', true], ['O(n²)', ['n^2'], 'cx', true], ['n2', ['n^2'], 'cx', true], ['n^3', ['n^2'], 'cx', false],
  ['2^n', ['2^n'], 'cx', true], ['O(2ⁿ)', ['2^n'], 'cx', true], ['n^(log_2 7)', ['n^(log2 7)'], 'cx', true], ['n^log₂7', ['n^(log2 7)'], 'cx', true],
  ['Θ(n^2.81)', ['n^2.81'], 'cx', true], ['sqrt(n) log n', ['√n log n'], 'cx', true], ['√n', ['√n'], 'cx', true],
  ['2^(n+1) - 1', ['2^(n+1)-1'], 'cx', true], ['3^(n/2)', ['3^(n/2)'], 'cx', true], ['O(V*E)', ['VE'], 'cx', true], ['O(VE)', ['VE'], 'cx', true],
  ['n(n+1)/2', ['n(n+1)/2'], 'cx', true], ['(m+1)*(n+1)', ['(m+1)(n+1)'], 'cx', true], ['3n + 3', ['3n+3'], 'cx', true], ['3n+2', ['3n+3'], 'cx', false],
  ['n^2 log n', ['n^2 log n'], 'cx', true], ['n² log n', ['n^2 log n'], 'cx', true], ['n^3 lg n', ['n^3 log n'], 'cx', true],
  ['55 1/3', ['55.333'], 'num', true], ['166/3', ['55.333'], 'num', true], ['55.33', ['55.333'], 'num', true], ['55', ['55.333'], 'num', false],
  ['2/3', ['2/3'], 'num', true], ['.67', ['2/3'], 'num', true], ['0.6', ['2/3'], 'num', false], ['1,000', ['1000'], 'num', true],
  ['6, 5, 8, 9, 3, 10, 15, 12, 16', ['6 5 8 9 3 10 15 12 16'], 'sn', true], ['[6,5,8,9,3,10,15,12,16]', ['6 5 8 9 3 10 15 12 16'], 'sn', true],
  ['-1', ['-1'], 'sn', true], ['1', ['-1'], 'sn', false], ['−1', ['-1'], 'sn', true], ['2, 5, 4, 7', ['2 5 4 7'], 'sn', true],
  ['4 2', ['2 4'], 'set', true], ['2,4', ['2 4'], 'set', true], ['2 3', ['2 4'], 'set', false],
  ['Basic Operation', ['basic operation'], 'txt', true], ['the basic operation', ['basic operation'], 'txt', true],
  ['B C C A D E', ['BCCADE'], 'txt', true], ['bccade', ['BCCADE'], 'txt', true], ['A→D→E→C', ['A D E C'], 'txt', true], ['A-D-E-C', ['A D E C'], 'txt', true],
  ['J2, J1, J4', ['J2 J1 J4'], 'txt', true], ['J1 J2 J4', ['J2 J1 J4'], 'txt', false], ['Memoization', ['memoization'], 'txt', true], ['memorization', ['memoization'], 'txt', false],
  ['A3 A2 A1 B1 B2 B3', ['A3 A2 A1 B1 B2 B3'], 'txt', true], ['"one"', ['one'], 'txt', true], ['1→2→4→3→1', ['1 2 4 3 1'], 'txt', true], ['Yes', ['yes'], 'txt', true]
];
let cf = 0;
for (const [inp, ans, mode, want] of cases) {
  const got = boxOK(inp, ans, mode);
  if (got !== want) { cf++; console.log('CASE FAIL', JSON.stringify(inp), ans, mode, 'want', want, 'got', got, '| norm', normCx(inp), normCx(ans[0])); }
}
console.log('phrasing cases', cases.length, 'failures', cf);
