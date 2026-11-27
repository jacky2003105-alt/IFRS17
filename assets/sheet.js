/* IFRS 17 講義：網頁試算表（模擬 Excel 操作）
 * 不依賴外部函式庫。每個 <div class="xl" data-sheet="id"> 會讀取 window.SHEETS[id] 建立一張可輸入公式的工作表。
 * 支援：相對／絕對參照（$A$1）、範圍、四則與次方、百分比、比較、& 串接，以及常用函數（見 FN）。
 * 操作：點選或方向鍵移動、直接打字或 F2 編輯、Enter 往下、Tab 往右、Delete 清除、
 *       Shift＋點選或拖曳選取範圍、Ctrl＋D 向下填滿、Ctrl＋R 向右填滿、Ctrl＋C／Ctrl＋V 複製貼上（公式的相對參照會跟著移動）。
 */
(function () {
  'use strict';

  // ---------- 位址 ----------
  const colName = c => { let s = ''; c++; while (c > 0) { const m = (c - 1) % 26; s = String.fromCharCode(65 + m) + s; c = Math.floor((c - 1) / 26); } return s; };
  const colIndex = s => { let n = 0; for (const ch of s) n = n * 26 + (ch.charCodeAt(0) - 64); return n - 1; };
  const addr = (r, c) => colName(c) + (r + 1);
  const parseAddr = a => { const m = /^\$?([A-Z]+)\$?(\d+)$/.exec(a); return m ? { r: +m[2] - 1, c: colIndex(m[1]) } : null; };
  function expandRange(key) { // 'A1:B3' -> list of addresses
    const [a, b] = key.split(':'); const p = parseAddr(a), q = parseAddr(b || a); const out = [];
    for (let r = Math.min(p.r, q.r); r <= Math.max(p.r, q.r); r++) for (let c = Math.min(p.c, q.c); c <= Math.max(p.c, q.c); c++) out.push(addr(r, c));
    return out;
  }

  // ---------- 錯誤值 ----------
  class XErr { constructor(code) { this.code = code; } toString() { return this.code; } }
  const ERR = { DIV0: new XErr('#DIV/0!'), VALUE: new XErr('#VALUE!'), REF: new XErr('#REF!'), NAME: new XErr('#NAME?'), NUM: new XErr('#NUM!'), NA: new XErr('#N/A'), CIRC: new XErr('#CIRC!') };
  const isErr = v => v instanceof XErr;

  // ---------- 詞法分析 ----------
  function tokenize(src) {
    const t = []; let i = 0;
    const re = {
      ws: /^\s+/, num: /^(\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?)/,
      str: /^"((?:[^"]|"")*)"/, ref: /^(\$?[A-Z]{1,3}\$?\d+)(?::(\$?[A-Z]{1,3}\$?\d+))?/,
      fn: /^([A-Z][A-Z0-9.]*)\s*\(/, bool: /^(TRUE|FALSE)\b/, op: /^(<>|<=|>=|[-+*/^&=<>%(),:;])/
    };
    while (i < src.length) {
      const s = src.slice(i); let m;
      if ((m = re.ws.exec(s))) { i += m[0].length; continue; }
      if ((m = re.str.exec(s))) { t.push({ k: 'str', v: m[1].replace(/""/g, '"') }); i += m[0].length; continue; }
      if ((m = re.fn.exec(s.toUpperCase())) && /^[A-Za-z]/.test(s)) { t.push({ k: 'fn', v: m[1] }); i += m[0].length; continue; }
      if ((m = re.bool.exec(s.toUpperCase()))) { t.push({ k: 'bool', v: m[1] === 'TRUE' }); i += m[0].length; continue; }
      if ((m = re.ref.exec(s.toUpperCase()))) { t.push({ k: 'ref', a: m[1], b: m[2] || null, raw: s.slice(0, m[0].length) }); i += m[0].length; continue; }
      if ((m = re.num.exec(s))) { t.push({ k: 'num', v: parseFloat(m[1]) }); i += m[0].length; continue; }
      if ((m = re.op.exec(s))) { t.push({ k: 'op', v: m[1] === ';' ? ',' : m[1] }); i += m[0].length; continue; }
      throw new XErr('#NAME?');
    }
    return t;
  }

  // ---------- 語法分析（遞迴下降） ----------
  function parse(src) {
    const t = tokenize(src); let p = 0;
    const peek = () => t[p], next = () => t[p++];
    const isOp = (v) => t[p] && t[p].k === 'op' && t[p].v === v;
    function cmp() { let a = concat(); while (t[p] && t[p].k === 'op' && ['=', '<>', '<', '>', '<=', '>='].includes(t[p].v)) { const o = next().v; a = { k: 'bin', o, a, b: concat() }; } return a; }
    function concat() { let a = add(); while (isOp('&')) { next(); a = { k: 'bin', o: '&', a, b: add() }; } return a; }
    function add() { let a = mul(); while (isOp('+') || isOp('-')) { const o = next().v; a = { k: 'bin', o, a, b: mul() }; } return a; }
    function mul() { let a = pow(); while (isOp('*') || isOp('/')) { const o = next().v; a = { k: 'bin', o, a, b: pow() }; } return a; }
    function pow() { let a = unary(); while (isOp('^')) { next(); a = { k: 'bin', o: '^', a, b: unary() }; } return a; }
    function unary() { if (isOp('-')) { next(); return { k: 'neg', a: unary() }; } if (isOp('+')) { next(); return unary(); } return pct(); }
    function pct() { let a = prim(); while (isOp('%')) { next(); a = { k: 'pct', a }; } return a; }
    function prim() {
      const x = next(); if (!x) throw ERR.VALUE;
      if (x.k === 'num') return { k: 'num', v: x.v };
      if (x.k === 'str') return { k: 'str', v: x.v };
      if (x.k === 'bool') return { k: 'bool', v: x.v };
      if (x.k === 'ref') return x.b ? { k: 'range', a: x.a, b: x.b } : { k: 'ref', a: x.a };
      if (x.k === 'fn') { const args = []; if (!isOp(')')) { do { if (isOp(',') || isOp(')')) args.push({ k: 'empty' }); else args.push(cmp()); } while (isOp(',') && next()); } if (!isOp(')')) throw ERR.VALUE; next(); return { k: 'fn', n: x.v, args }; }
      if (x.k === 'op' && x.v === '(') { const e = cmp(); if (!isOp(')')) throw ERR.VALUE; next(); return e; }
      throw ERR.VALUE;
    }
    const e = cmp(); if (p < t.length) throw ERR.VALUE; return e;
  }

  // ---------- 相對參照位移（複製、填滿） ----------
  function shiftFormula(f, dr, dc) {
    if (typeof f !== 'string' || f[0] !== '=') return f;
    return f.replace(/("(?:[^"]|"")*")|(\$?)([A-Za-z]{1,3})(\$?)(\d+)(?![A-Za-z0-9(])/g, (m, str, cd, col, rd, row) => {
      if (str) return str;
      const C = col.toUpperCase(); let c = colIndex(C), r = +row - 1;
      if (!cd) c += dc; if (!rd) r += dr;
      if (c < 0 || r < 0) return '#REF!';
      return cd + colName(c) + rd + (r + 1);
    });
  }

  // ---------- 函數 ----------
  const flat = (args) => { const o = []; for (const a of args) { if (Array.isArray(a)) for (const row of a) for (const v of row) o.push(v); else o.push(a); } return o; };
  const nums = (args) => flat(args).filter(v => typeof v === 'number');
  const firstErr = (arr) => flat(arr).find(isErr);
  const num = (v) => { if (isErr(v)) throw v; if (Array.isArray(v)) v = v[0][0]; if (typeof v === 'number') return v; if (typeof v === 'boolean') return v ? 1 : 0; if (v === '' || v == null) return 0; const n = Number(v); if (isNaN(n)) throw ERR.VALUE; return n; };
  function cnd(x) { // West (2005) 雙精度累積常態分配
    const X = Math.abs(x); let c;
    if (X > 37) c = 0; else { const e = Math.exp(-X * X / 2);
      if (X < 7.07106781186547) { let b = 3.52624965998911e-02 * X + 0.700383064443688; b = b * X + 6.37396220353165; b = b * X + 33.912866078383; b = b * X + 112.079291497871; b = b * X + 221.213596169931; b = b * X + 220.206867912376; c = e * b;
        b = 8.83883476483184e-02 * X + 1.75566716318264; b = b * X + 16.064177579207; b = b * X + 86.7807322029461; b = b * X + 296.564248779674; b = b * X + 637.333633378831; b = b * X + 793.826512519948; b = b * X + 440.413735824752; c = c / b; }
      else { let b = X + 0.65; b = X + 4 / b; b = X + 3 / b; b = X + 2 / b; b = X + 1 / b; c = e / b / 2.506628274631; } }
    return x > 0 ? 1 - c : c; }
  const erfc = z => 2 * cnd(-z * Math.SQRT2);
  function normInv(p) { if (p <= 0 || p >= 1) throw ERR.NUM; // Acklam
    const a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00];
    const b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01, -1.328068155288572e+01];
    const c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00];
    const d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00];
    const pl = 0.02425; let q, r, x;
    if (p < pl) { q = Math.sqrt(-2 * Math.log(p)); x = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1); }
    else if (p <= 1 - pl) { q = p - 0.5; r = q * q; x = (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1); }
    else { q = Math.sqrt(-2 * Math.log(1 - p)); x = -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1); }
    // 一次牛頓修正
    const e = 0.5 * erfc(-x / Math.SQRT2) - p; const u = e * Math.sqrt(2 * Math.PI) * Math.exp(x * x / 2); return x - u / (1 + x * u / 2);
  }
  function pvF(rate, nper, pmt, fv = 0, type = 0) { if (rate === 0) return -(pmt * nper + fv); const v = Math.pow(1 + rate, nper); return -(pmt * (1 + rate * type) * (v - 1) / rate + fv) / v; }
  function fvF(rate, nper, pmt, pv = 0, type = 0) { if (rate === 0) return -(pv + pmt * nper); const v = Math.pow(1 + rate, nper); return -(pv * v + pmt * (1 + rate * type) * (v - 1) / rate); }
  function pmtF(rate, nper, pv, fv = 0, type = 0) { if (rate === 0) return -(pv + fv) / nper; const v = Math.pow(1 + rate, nper); return -(rate * (pv * v + fv)) / ((1 + rate * type) * (v - 1)); }
  function solve(f, guess) { let x = guess; for (let i = 0; i < 100; i++) { const y = f(x), h = 1e-7 * Math.max(1, Math.abs(x)), d = (f(x + h) - y) / h; if (!isFinite(d) || d === 0) break; const nx = x - y / d; if (Math.abs(nx - x) < 1e-12) return nx; x = nx; } if (Math.abs(f(x)) < 1e-7) return x; throw ERR.NUM; }
  const FN = {
    SUM: a => nums(a).reduce((s, v) => s + v, 0),
    PRODUCT: a => nums(a).reduce((s, v) => s * v, 1),
    AVERAGE: a => { const n = nums(a); if (!n.length) throw ERR.DIV0; return n.reduce((s, v) => s + v, 0) / n.length; },
    MIN: a => { const n = nums(a); return n.length ? Math.min(...n) : 0; },
    MAX: a => { const n = nums(a); return n.length ? Math.max(...n) : 0; },
    COUNT: a => nums(a).length,
    SUMPRODUCT: a => { const arrs = a.map(x => Array.isArray(x) ? flat([x]) : [x]); const n = arrs[0].length; if (arrs.some(x => x.length !== n)) throw ERR.VALUE; let s = 0; for (let i = 0; i < n; i++) { let p = 1; for (const x of arrs) { const v = x[i]; if (isErr(v)) throw v; p *= (typeof v === 'number' ? v : 0); } s += p; } return s; },
    SUMSQ: a => nums(a).reduce((s, v) => s + v * v, 0),
    ABS: a => Math.abs(num(a[0])), INT: a => Math.floor(num(a[0])), SIGN: a => Math.sign(num(a[0])),
    ROUND: a => { const k = Math.pow(10, num(a[1] ?? 0)); return Math.round(num(a[0]) * k + (num(a[0]) >= 0 ? 1e-9 : -1e-9)) / k; },
    ROUNDUP: a => { const k = Math.pow(10, num(a[1] ?? 0)), x = num(a[0]); return (x >= 0 ? Math.ceil(x * k - 1e-9) : Math.floor(x * k + 1e-9)) / k; },
    ROUNDDOWN: a => { const k = Math.pow(10, num(a[1] ?? 0)), x = num(a[0]); return (x >= 0 ? Math.floor(x * k + 1e-9) : Math.ceil(x * k - 1e-9)) / k; },
    EXP: a => Math.exp(num(a[0])), LN: a => { const x = num(a[0]); if (x <= 0) throw ERR.NUM; return Math.log(x); },
    LOG: a => { const x = num(a[0]), b = a[1] === undefined ? 10 : num(a[1]); if (x <= 0) throw ERR.NUM; return Math.log(x) / Math.log(b); },
    LOG10: a => Math.log10(num(a[0])), SQRT: a => { const x = num(a[0]); if (x < 0) throw ERR.NUM; return Math.sqrt(x); },
    POWER: a => Math.pow(num(a[0]), num(a[1])), MOD: a => { const x = num(a[0]), y = num(a[1]); if (y === 0) throw ERR.DIV0; return x - y * Math.floor(x / y); },
    IF: a => (num(a[0]) ? (a[1] ?? true) : (a[2] ?? false)),
    AND: a => flat(a).every(v => num(v)), OR: a => flat(a).some(v => num(v)), NOT: a => !num(a[0]),
    NPV: a => { const r = num(a[0]); const v = nums(a.slice(1)); return v.reduce((s, x, i) => s + x / Math.pow(1 + r, i + 1), 0); },
    PV: a => pvF(num(a[0]), num(a[1]), num(a[2] ?? 0), num(a[3] ?? 0), num(a[4] ?? 0)),
    FV: a => fvF(num(a[0]), num(a[1]), num(a[2] ?? 0), num(a[3] ?? 0), num(a[4] ?? 0)),
    PMT: a => pmtF(num(a[0]), num(a[1]), num(a[2]), num(a[3] ?? 0), num(a[4] ?? 0)),
    NPER: a => { const r = num(a[0]), pmt = num(a[1]), pv = num(a[2]), fv = num(a[3] ?? 0), ty = num(a[4] ?? 0); if (r === 0) return -(pv + fv) / pmt; const z = pmt * (1 + r * ty) / r; return Math.log((z - fv) / (z + pv)) / Math.log(1 + r); },
    RATE: a => { const n = num(a[0]), pmt = num(a[1]), pv = num(a[2]), fv = num(a[3] ?? 0), ty = num(a[4] ?? 0); return solve(r => Math.abs(r) < 1e-12 ? pv + pmt * n + fv : pv * Math.pow(1 + r, n) + pmt * (1 + r * ty) * (Math.pow(1 + r, n) - 1) / r + fv, a[5] === undefined ? 0.1 : num(a[5])); },
    IRR: a => { const v = nums([a[0]]); return solve(r => v.reduce((s, x, i) => s + x / Math.pow(1 + r, i), 0), a[1] === undefined ? 0.1 : num(a[1])); },
    INDEX: a => { const m = a[0]; if (!Array.isArray(m)) return m; let r = num(a[1] ?? 1), c = a[2] === undefined ? 1 : num(a[2]); if (m.length === 1 && a[2] === undefined) { c = r; r = 1; } const row = m[r - 1]; if (!row || row[c - 1] === undefined) throw ERR.REF; return row[c - 1]; },
    MATCH: a => { const x = a[0], arr = flat([a[1]]), ty = a[2] === undefined ? 1 : num(a[2]); if (ty === 0) { const i = arr.findIndex(v => v === x || (typeof v === 'string' && typeof x === 'string' && v.toLowerCase() === x.toLowerCase())); if (i < 0) throw ERR.NA; return i + 1; } let k = -1; for (let i = 0; i < arr.length; i++) { if (typeof arr[i] === 'number' && (ty > 0 ? arr[i] <= x : arr[i] >= x)) k = i; } if (k < 0) throw ERR.NA; return k + 1; },
    VLOOKUP: a => { const x = a[0], m = a[1], col = num(a[2]), exact = a[3] !== undefined && !num(a[3]); let hit = -1; for (let i = 0; i < m.length; i++) { const v = m[i][0]; if (exact ? v === x : (typeof v === 'number' && v <= x)) { hit = i; if (exact) break; } } if (hit < 0) throw ERR.NA; return m[hit][col - 1]; },
    'NORM.S.INV': a => normInv(num(a[0])), NORMSINV: a => normInv(num(a[0])),
    'NORM.S.DIST': a => { const x = num(a[0]); return (a[1] === undefined || num(a[1])) ? 0.5 * erfc(-x / Math.SQRT2) : Math.exp(-x * x / 2) / Math.sqrt(2 * Math.PI); },
    'NORM.INV': a => num(a[1]) + num(a[2]) * normInv(num(a[0])),
    'NORM.DIST': a => { const z = (num(a[0]) - num(a[1])) / num(a[2]); return num(a[3]) ? 0.5 * erfc(-z / Math.SQRT2) : Math.exp(-z * z / 2) / (Math.sqrt(2 * Math.PI) * num(a[2])); },
    IFERROR: null, // 特別處理
    PI: () => Math.PI,
  };

  // ---------- 工作表模型 ----------
  class Model {
    constructor(nr, nc) { this.nr = nr; this.nc = nc; this.raw = {}; this.cache = {}; }
    set(a, v) { if (v === '' || v == null) delete this.raw[a]; else this.raw[a] = v; this.cache = {}; }
    get(a) { return this.raw[a]; }
    value(a, stack = new Set()) {
      if (a in this.cache) return this.cache[a];
      if (stack.has(a)) return ERR.CIRC;
      const raw = this.raw[a]; let v;
      if (raw === undefined) v = '';
      else if (typeof raw === 'number') v = raw;
      else if (typeof raw === 'string' && raw[0] === '=') {
        stack.add(a);
        try { v = this.evalNode(parse(raw.slice(1)), stack); if (Array.isArray(v)) v = v[0][0]; }
        catch (e) { v = isErr(e) ? e : ERR.VALUE; }
        stack.delete(a);
      } else { const s = String(raw).trim(); const n = /^-?\d*\.?\d+(e[+-]?\d+)?%?$/i.test(s.replace(/,/g, '')) ? parseFloat(s.replace(/,/g, '')) / (s.endsWith('%') ? 100 : 1) : NaN; v = isNaN(n) ? raw : n; }
      if (typeof v === 'number' && !isFinite(v)) v = ERR.NUM;
      this.cache[a] = v; return v;
    }
    evalNode(n, st) {
      switch (n.k) {
        case 'num': case 'str': case 'bool': return n.v;
        case 'empty': return undefined;
        case 'ref': { const p = parseAddr(n.a); if (!p || p.r >= this.nr || p.c >= this.nc) return ERR.REF; const v = this.value(addr(p.r, p.c), st); return v; }
        case 'range': { const p = parseAddr(n.a), q = parseAddr(n.b); const out = []; for (let r = Math.min(p.r, q.r); r <= Math.max(p.r, q.r); r++) { const row = []; for (let c = Math.min(p.c, q.c); c <= Math.max(p.c, q.c); c++) row.push(this.value(addr(r, c), st)); out.push(row); } return out; }
        case 'neg': return -num(this.evalNode(n.a, st));
        case 'pct': return num(this.evalNode(n.a, st)) / 100;
        case 'bin': {
          const A = this.evalNode(n.a, st), B = this.evalNode(n.b, st);
          if (isErr(A)) return A; if (isErr(B)) return B;
          const a1 = Array.isArray(A) ? A[0][0] : A, b1 = Array.isArray(B) ? B[0][0] : B;
          switch (n.o) {
            case '+': return num(a1) + num(b1); case '-': return num(a1) - num(b1); case '*': return num(a1) * num(b1);
            case '/': { const d = num(b1); if (d === 0) return ERR.DIV0; return num(a1) / d; }
            case '^': return Math.pow(num(a1), num(b1)); case '&': return String(a1 ?? '') + String(b1 ?? '');
            case '=': return a1 === b1; case '<>': return a1 !== b1; case '<': return a1 < b1; case '>': return a1 > b1; case '<=': return a1 <= b1; case '>=': return a1 >= b1;
          }
          return ERR.VALUE;
        }
        case 'fn': {
          if (n.n === 'IFERROR') { const v = this.evalNode(n.args[0], st); return isErr(v) ? this.evalNode(n.args[1], st) : v; }
          if (n.n === 'IF') { const c = this.evalNode(n.args[0], st); if (isErr(c)) return c; return num(c) ? (n.args[1] ? this.evalNode(n.args[1], st) : true) : (n.args[2] ? this.evalNode(n.args[2], st) : false); }
          const f = FN[n.n]; if (!f) return ERR.NAME;
          const args = n.args.map(x => this.evalNode(x, st));
          const e = args.find(x => isErr(x)); if (e && !['COUNT'].includes(n.n)) return e;
          try { return f(args); } catch (err) { return isErr(err) ? err : ERR.VALUE; }
        }
      }
      return ERR.VALUE;
    }
  }

  // ---------- 數字格式 ----------
  function fmt(v, f) {
    if (isErr(v)) return v.code; if (typeof v === 'boolean') return v ? 'TRUE' : 'FALSE';
    if (typeof v !== 'number') return v == null ? '' : String(v);
    if (!f) { if (Math.abs(v) >= 1e9 || (Math.abs(v) < 1e-4 && v !== 0)) return v.toExponential(4); return String(+v.toFixed(Math.abs(v) < 1 ? 6 : 4)); }
    const pct = f.endsWith('%'); const body = pct ? f.slice(0, -1) : f; const dec = (body.split('.')[1] || '').length; const comma = body.includes(',');
    let x = pct ? v * 100 : v; let s = Math.abs(x).toFixed(dec);
    if (comma) { const [i, d] = s.split('.'); s = i.replace(/\B(?=(\d{3})+(?!\d))/g, ',') + (d ? '.' + d : ''); }
    return (x < 0 && +s.replace(/,/g, '') !== 0 ? '-' : '') + s + (pct ? '%' : '');
  }
  function fmtMap(spec) { const m = {}; for (const k in spec || {}) for (const a of expandRange(k)) m[a] = spec[k]; return m; }

  // ---------- 介面 ----------
  const H = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
  function mount(root) {
    const def = (window.SHEETS || {})[root.dataset.sheet]; if (!def) { root.textContent = '找不到練習資料：' + root.dataset.sheet; return; }
    const M = new Model(def.rows, def.cols);
    const given = {}; for (const k in def.cells || {}) given[k] = def.cells[k];
    const targets = def.targets || {};       // 位址 -> 解答公式
    const fmts = fmtMap(def.fmt), styles = fmtMap(def.style);
    const store = 'xl:' + def.id;
    const load = () => { for (const k in given) M.set(k, given[k]); let saved = null; try { saved = JSON.parse(localStorage.getItem(store) || 'null'); } catch (e) { } if (saved) for (const k in saved) if (!(k in given)) M.set(k, saved[k]); };
    const save = () => { const o = {}; for (const k in M.raw) if (!(k in given)) o[k] = M.raw[k]; try { localStorage.setItem(store, JSON.stringify(o)); } catch (e) { } };
    load();
    // 解答值（以解答公式在乾淨模型上計算）
    const S = new Model(def.rows, def.cols); for (const k in given) S.set(k, given[k]); for (const k in targets) S.set(k, targets[k]);
    const expect = {}; for (const k in targets) expect[k] = S.value(k);

    root.innerHTML = '';
    const bar = H('div', 'xl-bar');
    const nameBox = H('span', 'xl-name'); const fx = H('span', 'xl-fx', 'f<sub>x</sub>'); const input = H('input', 'xl-input'); input.setAttribute('aria-label', '公式列');
    bar.append(nameBox, fx, input);
    const tools = H('div', 'xl-tools');
    const btn = (t, title, fn) => { const b = H('button', '', t); b.type = 'button'; b.title = title; b.onclick = fn; tools.appendChild(b); return b; };
    const wrap = H('div', 'xl-wrap'); const tbl = H('table', 'xl-grid'); wrap.appendChild(tbl);
    const msg = H('div', 'xl-msg'); msg.setAttribute('aria-live', 'polite');
    root.append(tools, bar, wrap, msg);

    let sel = { r: 0, c: 0 }, anchor = null, editing = false, showF = false, clip = null, marks = {};
    // 表格
    const head = H('tr'); head.appendChild(H('th', 'xl-corner'));
    for (let c = 0; c < def.cols; c++) { const th = H('th', 'xl-ch', colName(c)); if (def.widths && def.widths[colName(c)]) th.style.width = def.widths[colName(c)] + 'px'; head.appendChild(th); }
    tbl.appendChild(head);
    const tds = {};
    for (let r = 0; r < def.rows; r++) { const tr = H('tr'); tr.appendChild(H('th', 'xl-rh', String(r + 1))); for (let c = 0; c < def.cols; c++) { const a = addr(r, c); const td = H('td'); td.dataset.a = a; if (a in given) td.classList.add(typeof given[a] === 'string' && given[a][0] === '=' ? 'xl-given-f' : 'xl-given'); if (a in targets) td.classList.add('xl-target'); if (styles[a]) td.classList.add(...styles[a].split(' ').map(s => 'xc-' + s)); tds[a] = td; tr.appendChild(td); } tbl.appendChild(tr); }
    function paint() {
      for (const a in tds) { const td = tds[a]; const raw = M.get(a); const v = M.value(a);
        td.textContent = showF && typeof raw === 'string' && raw[0] === '=' ? raw : fmt(v, fmts[a]);
        td.classList.toggle('xl-num', typeof v === 'number'); td.classList.toggle('xl-err', isErr(v));
        td.classList.toggle('xl-ok', marks[a] === 1); td.classList.toggle('xl-bad', marks[a] === 0);
      }
      const [r0, r1, c0, c1] = rect();
      for (const a in tds) { const p = parseAddr(a); tds[a].classList.toggle('xl-sel', p.r >= r0 && p.r <= r1 && p.c >= c0 && p.c <= c1); tds[a].classList.toggle('xl-active', p.r === sel.r && p.c === sel.c); }
      const A = addr(sel.r, sel.c); nameBox.textContent = A + (anchor && (anchor.r !== sel.r || anchor.c !== sel.c) ? ':' + addr(anchor.r, anchor.c) : '');
      if (!editing) { const raw = M.get(A); input.value = raw === undefined ? '' : String(raw); }
      input.readOnly = A in given;
    }
    function rect() { const a = anchor || sel; return [Math.min(a.r, sel.r), Math.max(a.r, sel.r), Math.min(a.c, sel.c), Math.max(a.c, sel.c)]; }
    function go(r, c, extend) { r = Math.max(0, Math.min(def.rows - 1, r)); c = Math.max(0, Math.min(def.cols - 1, c)); if (extend) { if (!anchor) anchor = { ...sel }; } else anchor = null; sel = { r, c }; paint(); const td = tds[addr(r, c)]; if (td && td.scrollIntoView) td.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }
    function commit(a, v) { if (a in given) { say('這一格是題目給的資料，不能修改。'); return; } v = (v ?? '').trim(); if (v.startsWith('＝')) v = '=' + v.slice(1); M.set(a, v); delete marks[a]; save(); }
    function say(t, cls) { msg.className = 'xl-msg' + (cls ? ' ' + cls : ''); msg.innerHTML = t; }
    function fill(dir) { const [r0, r1, c0, c1] = rect(); if (dir === 'down' && r1 > r0) { for (let c = c0; c <= c1; c++) { const src = M.get(addr(r0, c)); for (let r = r0 + 1; r <= r1; r++) { const a = addr(r, c); if (!(a in given)) { M.set(a, typeof src === 'string' ? shiftFormula(src, r - r0, 0) : src); delete marks[a]; } } } }
      else if (dir === 'right' && c1 > c0) { for (let r = r0; r <= r1; r++) { const src = M.get(addr(r, c0)); for (let c = c0 + 1; c <= c1; c++) { const a = addr(r, c); if (!(a in given)) { M.set(a, typeof src === 'string' ? shiftFormula(src, 0, c - c0) : src); delete marks[a]; } } } }
      else { say('先選取一個範圍（第一列放公式），再按「向下填滿」。'); return; } save(); paint(); }
    function copy() { const [r0, r1, c0, c1] = rect(); clip = { r0, c0, data: [] }; for (let r = r0; r <= r1; r++) { const row = []; for (let c = c0; c <= c1; c++) row.push(M.get(addr(r, c))); clip.data.push(row); } say('已複製 ' + addr(r0, c0) + (r1 > r0 || c1 > c0 ? ':' + addr(r1, c1) : '') + '，到目的格按 Ctrl＋V 貼上。'); }
    function paste() {
      if (!clip) return; const [r0, r1, c0, c1] = rect(); const h = clip.data.length, w = clip.data[0].length;
      // 和 Excel 一樣：選取範圍是複製範圍的整數倍時，重複貼滿整個選取範圍
      const H = (r1 - r0 + 1) % h === 0 ? r1 - r0 + 1 : h, W = (c1 - c0 + 1) % w === 0 ? c1 - c0 + 1 : w;
      for (let i = 0; i < H; i++) for (let j = 0; j < W; j++) {
        const r = r0 + i, c = c0 + j; if (r >= def.rows || c >= def.cols) continue; const a = addr(r, c); if (a in given) continue;
        const v = clip.data[i % h][j % w], sr = clip.r0 + (i % h), sc = clip.c0 + (j % w);
        M.set(a, typeof v === 'string' ? shiftFormula(v, r - sr, c - sc) : v); delete marks[a];
      }
      save(); paint();
    }
    // 事件
    tbl.addEventListener('mousedown', e => { const td = e.target.closest('td'); if (!td) return; e.preventDefault(); if (editing) finishEdit(); const p = parseAddr(td.dataset.a); go(p.r, p.c, e.shiftKey); root.focus(); dragging = true; });
    let dragging = false;
    tbl.addEventListener('mouseover', e => { if (!dragging) return; const td = e.target.closest('td'); if (!td) return; const p = parseAddr(td.dataset.a); if (!anchor) anchor = { ...sel }; sel = p; paint(); });
    document.addEventListener('mouseup', () => { dragging = false; });
    tbl.addEventListener('dblclick', e => { const td = e.target.closest('td'); if (!td) return; startEdit(); });
    root.tabIndex = 0;
    function startEdit(ch) { const A = addr(sel.r, sel.c); if (A in given) { say('這一格是題目給的資料。'); return; } editing = true; input.readOnly = false; if (ch !== undefined) input.value = ch; input.focus(); const n = input.value.length; input.setSelectionRange(n, n); }
    function finishEdit(move) { if (!editing) return; editing = false; commit(addr(sel.r, sel.c), input.value); if (move === 'down') go(sel.r + 1, sel.c); else if (move === 'right') go(sel.r, sel.c + 1); else paint(); root.focus(); }
    input.addEventListener('focus', () => { const A = addr(sel.r, sel.c); if (!(A in given)) editing = true; });
    input.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); finishEdit('down'); } else if (e.key === 'Tab') { e.preventDefault(); finishEdit('right'); } else if (e.key === 'Escape') { editing = false; paint(); root.focus(); } });
    input.addEventListener('blur', () => { if (editing) finishEdit(); });
    root.addEventListener('keydown', e => {
      if (e.target === input) return;
      const k = e.key, mod = e.ctrlKey || e.metaKey;
      if (mod && (k === 'd' || k === 'D')) { e.preventDefault(); fill('down'); return; }
      if (mod && (k === 'r' || k === 'R')) { e.preventDefault(); fill('right'); return; }
      if (mod && (k === 'c' || k === 'C')) { e.preventDefault(); copy(); return; }
      if (mod && (k === 'v' || k === 'V')) { e.preventDefault(); paste(); return; }
      if (mod && k === '`') { e.preventDefault(); toggleF(); return; }
      const mv = { ArrowUp: [-1, 0], ArrowDown: [1, 0], ArrowLeft: [0, -1], ArrowRight: [0, 1] }[k];
      if (mv) { e.preventDefault(); go(sel.r + mv[0], sel.c + mv[1], e.shiftKey); return; }
      if (k === 'Enter') { e.preventDefault(); go(sel.r + 1, sel.c); return; }
      if (k === 'Tab') { e.preventDefault(); go(sel.r, sel.c + (e.shiftKey ? -1 : 1)); return; }
      if (k === 'F2') { e.preventDefault(); startEdit(); return; }
      if (k === 'Delete' || k === 'Backspace') { e.preventDefault(); const [r0, r1, c0, c1] = rect(); for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) { const a = addr(r, c); if (!(a in given)) { M.set(a, ''); delete marks[a]; } } save(); paint(); return; }
      if (k.length === 1 && !mod) { e.preventDefault(); startEdit(k); }
    });
    function toggleF() { showF = !showF; fBtn.textContent = showF ? '顯示數值' : '顯示公式'; paint(); }
    // 工具列
    btn('向下填滿', '選取範圍後，把第一列的公式往下複製（Ctrl＋D）', () => fill('down'));
    btn('向右填滿', '選取範圍後，把第一欄的公式往右複製（Ctrl＋R）', () => fill('right'));
    const fBtn = btn('顯示公式', '切換顯示公式或數值（Ctrl＋`）', toggleF);
    btn('檢查答案', '比對黃色格子的計算結果', () => {
      let ok = 0, tot = 0, empty = 0; marks = {};
      for (const a in targets) { tot++; const v = M.value(a), x = expect[a]; if (M.get(a) === undefined) { empty++; continue; }
        const good = typeof x === 'number' ? (typeof v === 'number' && Math.abs(v - x) <= (def.tol ?? 1e-6) * Math.max(1, Math.abs(x))) : v === x; marks[a] = good ? 1 : 0; if (good) ok++; }
      paint(); say(ok === tot ? `全部 ${tot} 格都正確。` : `${ok}／${tot} 格正確` + (empty ? `，還有 ${empty} 格沒填` : '') + '。紅框的格子再檢查一次，或選取那一格按「提示」。', ok === tot ? 'xl-good' : 'xl-warn');
    });
    btn('提示', '顯示目前這一格的提示', () => { const A = addr(sel.r, sel.c); if (!(A in targets)) { say('選取一個黃色格子再按「提示」。'); return; } const h = (def.hints || {})[A]; say(`<b>${A}</b>：` + (h ? h + '　' : '') + `參考公式 <code>${targets[A].replace(/</g, '&lt;')}</code>，結果應為 <b>${fmt(expect[A], fmts[A])}</b>。`); });
    btn('顯示解答', '把所有黃色格子填入參考公式', () => { for (const a in targets) M.set(a, targets[a]); marks = {}; save(); paint(); say('已填入參考公式。按「顯示公式」可以看到每一格怎麼寫。'); });
    btn('重設', '清除自己輸入的內容', () => { M.raw = {}; M.cache = {}; marks = {}; for (const k in given) M.set(k, given[k]); try { localStorage.removeItem(store); } catch (e) { } paint(); say('已清除。'); });
    if (def.xlsx) { const a = H('a', 'xl-dl', '下載 xlsx'); a.href = def.xlsx; a.setAttribute('download', ''); tools.appendChild(a); }
    paint(); say(def.intro || '黃色格子是要你填的。點一格，直接輸入以 = 開頭的公式，按 Enter。');
    root._xl = { M, targets, expect, fill, commit, go, paint, toggleF };
  }
  window.XL = { mount, Model, parse, shiftFormula, fmt, FN, addr, parseAddr };
  if (typeof document !== 'undefined') document.addEventListener('DOMContentLoaded', () => document.querySelectorAll('.xl[data-sheet]').forEach(mount));
})();
