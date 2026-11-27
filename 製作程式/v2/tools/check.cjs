// 交付前自動檢查（規則 14.8）：桌機 1366 與手機 390；KaTeX、殘字、橫向捲動、主控台、錨點、解答按鈕、試算表、深色模式。
// 用法：node tools/check.cjs [index ch01 ...]
const { chromium } = require('playwright');
const path = require('path');
const SITE = path.resolve(__dirname, '..', 'site');
(async () => {
  const b = await chromium.launch();
  const all = ['index', 'exam', 'notes', ...Array.from({ length: 19 }, (_, i) => 'ch' + String(i + 1).padStart(2, '0'))];
  const pages = process.argv.slice(2).length ? process.argv.slice(2) : all;
  let bad = 0, sheets = 0;
  for (const pg of pages) for (const [w, h, nm, theme] of [[1366, 900, 'd', 'light'], [390, 844, 'm', 'dark']]) {
    const p = await b.newPage({ viewport: { width: w, height: h }, colorScheme: theme }); const errs = [];
    p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.goto('file://' + path.join(SITE, pg + '.html')); await p.waitForTimeout(600);
    const r = await p.evaluate(() => {
      const main = document.querySelector('main') || document.body;
      const txt = [...main.querySelectorAll('p,li,td,h2,h3,h4,dd,figcaption')].filter(e => !e.closest('.xl,code,.katex,.xl-block'))
        .map(e => { const c = e.cloneNode(true); c.querySelectorAll('.katex,code').forEach(k => k.remove()); return c.textContent; })
        .filter(t => /\\\(|\\\)|\\\[|\\frac|\\text|\\times|(^|[^A-Z])\$[^$\s][^$]*\$|(^|[^a-zA-Z])imes|(^|[^a-zA-Z])rac\{/.test(t)).map(t => t.slice(0, 60)).slice(0, 3);
      const ids = new Set([...document.querySelectorAll('[id]')].map(e => e.id));
      const brokenHash = [...document.querySelectorAll('a[href^="#"]')].map(a => a.getAttribute('href').slice(1)).filter(h => h && !ids.has(decodeURIComponent(h))).slice(0, 5);
      return { sw: document.documentElement.scrollWidth, kerr: document.querySelectorAll('.katex-error').length, raw: txt, brokenHash,
        img: [...document.querySelectorAll('img')].filter(i => !i.naturalWidth).length, q: document.querySelectorAll('main .q').length };
    });
    // 解答按鈕：預設收起 → 單題展開 → 全部顯示 → 全部收起
    let toggles = 'n/a';
    if (r.q && pg !== 'exam') {
      const t0 = await p.locator('.rd-float').textContent();
      await p.locator('main .q .toggle').first().click(); const t1 = await p.locator('.rd-float').textContent();
      await p.locator('.rd-float').click(); const t2 = await p.locator('.rd-float').textContent();
      const hiddenAfterHide = await p.evaluate(() => [...document.querySelectorAll('main .q .sol')].every(s => s.hidden));
      await p.locator('.rd-float').click(); const t3 = await p.locator('.rd-float').textContent();
      const allOpen = await p.evaluate(() => [...document.querySelectorAll('main .q .sol')].every(s => !s.hidden));
      toggles = (t0 === '顯示全部解答' && t1 === '隱藏全部解答' && t2 === '顯示全部解答' && hiddenAfterHide && t3 === '隱藏全部解答' && allOpen) ? 'ok' : `BAD ${t0}/${t1}/${t2}/${hiddenAfterHide}/${t3}/${allOpen}`;
    }
    const kerrAfter = await p.evaluate(() => document.querySelectorAll('.katex-error').length);
    const swAfter = await p.evaluate(() => document.documentElement.scrollWidth);
    let xl = '';
    if (nm === 'd') {
      const n = await p.locator('.xl-block').count();
      for (let i = 0; i < n; i++) {
        const blk = p.locator('.xl-block').nth(i);
        await blk.getByRole('button', { name: '顯示解答' }).click(); await blk.getByRole('button', { name: '檢查答案' }).click();
        const msg = (await blk.locator('.xl-msg').textContent()); sheets++;
        if (!/全部 \d+ 格都正確/.test(msg)) { xl += ' ' + (await blk.locator('.xl').getAttribute('data-sheet')) + ':' + msg.slice(0, 30); bad++; }
        await blk.getByRole('button', { name: '重設' }).click();
      }
    }
    const ok = r.sw <= w && !r.kerr && !kerrAfter && swAfter <= w && !r.raw.length && !r.brokenHash.length && !r.img && !errs.length && (toggles === 'ok' || toggles === 'n/a') && !xl;
    if (!ok) bad++;
    console.log(ok ? 'OK ' : 'BAD', pg, nm, JSON.stringify({ sw: r.sw, kerr: r.kerr + kerrAfter, raw: r.raw, brokenHash: r.brokenHash, q: r.q, toggles }), xl, errs.slice(0, 3).join(' | '));
    await p.close();
  }
  console.log('sheets checked', sheets, 'problems', bad);
  await b.close();
})();
