// 產生每章 PDF：每一節（第 19 章為每一題）一頁、頁高依內容、附書籤；試算表填入參考解答。
// 用法：node tools/pdf.cjs [ch01 ch02 ...]   輸出 site/pdf/<檔名>.pdf
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const ROOT = path.resolve(__dirname, '..');
const SITE = path.join(ROOT, 'site');
const TITLES = JSON.parse(fs.readFileSync(path.join(ROOT, 'tools', 'titles.json'), 'utf8'));

(async () => {
  const pages = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(TITLES);
  const b = await chromium.launch();
  for (const pg of pages) {
    const p = await b.newPage({ viewport: { width: 703, height: 1100 } });
    await p.goto('file://' + path.join(SITE, pg + '.html'));
    await p.waitForTimeout(500);
    await p.emulateMedia({ media: 'print' });
    const qmode = pg === 'ch19';
    const info = await p.evaluate((qmode) => {
      // 1. 試算表：填入參考解答，太寬的縮小
      document.querySelectorAll('.xl').forEach(r => { const x = r._xl; if (x && x.targets) { for (const a in x.targets) x.M.set(a, x.targets[a]); x.paint && x.paint(); } });
      document.querySelectorAll('.xl-wrap').forEach(w => { w.style.maxHeight = 'none'; w.style.overflow = 'visible'; });
      // 2. 解答全部展開
      document.querySelectorAll('.sol').forEach(s => { s.hidden = false; });
      // 3. 切成頁面單位
      const main = document.querySelector('main');
      document.querySelectorAll('.ch-toc, .crumbs, .pdf-dl, .rd-weak').forEach(e => e.remove());
      const head = [main.querySelector('.ch-head'), main.querySelector('.ch-intro')].filter(Boolean);
      const secs = [...main.querySelectorAll('section.sec')];
      const units = [];
      if (!qmode) {
        secs.forEach((s, i) => units.push(i === 0 ? [...head, s] : [s]));
      } else {
        let cur = [...head], hasQ = false;
        secs.forEach(s => {
          [...s.childNodes].forEach(n => {
            if (n.nodeType !== 1) return;
            const isQ = n.matches('article.q'), isH = /^H2$/.test(n.tagName);
            if (isQ) { if (hasQ) { units.push(cur); cur = []; } cur.push(n); hasQ = true; }
            else if (isH && hasQ) { units.push(cur); cur = [n]; hasQ = false; }
            else cur.push(n);
          });
        });
        if (cur.length) units.push(cur);
      }
      const frag = document.createElement('div'); frag.className = 'pdf-units';
      units.forEach((u, i) => { const d = document.createElement('div'); d.className = 'pdf-unit'; d.style.page = 'p' + i; d.style.breakBefore = i ? 'page' : 'auto'; d.style.breakInside = 'auto'; u.forEach(n => d.appendChild(n)); frag.appendChild(d); });
      [...main.children].forEach(c => { if (!c.classList.contains('pager')) c.remove(); });
      main.prepend(frag);
      // 4. 太寬的試算表與表格縮小到頁寬
      const W = main.clientWidth;
      const fit = el => { const sw = el.scrollWidth, cw = el.clientWidth; if (cw > 0 && sw > cw + 2) { el.style.zoom = (cw / sw * 0.995).toFixed(4); el.style.overflow = 'visible'; } };
      main.querySelectorAll('table').forEach(fit);
      main.querySelectorAll('.xl-wrap, .table-wrap, pre').forEach(fit);
      main.querySelectorAll('.katex-display').forEach(d => { fit(d); const k = d.querySelector(':scope > .katex'); if (k) fit(k); });
      // 展示式：以 .katex-html 的實際寬度為準再縮一次（.katex 自己捲動時 scrollWidth 量不到）
      // 列印時字型度量和螢幕略有不同，接近滿版的展示式再留 12% 餘裕，避免右緣被裁切
      main.querySelectorAll('.katex-display').forEach(d => { const h = d.querySelector('.katex-html'), k = d.querySelector('.katex'); if (!h || !k) return; const bs = [...h.querySelectorAll(':scope > .base, :scope > .tag')].map(e => e.getBoundingClientRect()); if (!bs.length) return; const w = Math.max(...bs.map(r => r.right)) - Math.min(...bs.map(r => r.left)), W = d.clientWidth; if (W > 0 && w > W * 0.88) { k.style.zoom = ((parseFloat(k.style.zoom) || 1) * W * 0.88 / w).toFixed(4); k.style.overflow = 'visible'; } });
      // 5. 量每一頁的高度（px）
      return [...document.querySelectorAll('.pdf-unit')].map(d => d.getBoundingClientRect().height);
    }, qmode);
    // 6. 第一輪：每單位印在 5000mm 高的頁面上，量實際列印高度（螢幕量測比列印矮約一成）
    const base = '\nhtml,body{margin:0!important;padding:0!important}\nmain.wrap{padding-bottom:0!important;margin-bottom:0!important}\nmain.wrap::after,body::after{content:none!important}\na.skip{display:none!important}\n.pdf-unit{padding:0}\nsection.sec{margin:0;box-shadow:none}\n.xl-steps{margin-bottom:6px}';
    const probe = info.map((h, i) => `@page p${i}{size:210mm 5000mm;margin:12mm 12mm 15mm 12mm}`).join('\n') + base;
    const tag = await p.addStyleTag({ content: probe });
    await p.waitForTimeout(200);
    const tmp = path.join(require('os').tmpdir(), 'probe_' + pg + '.pdf');
    await p.pdf({ path: tmp, preferCSSPageSize: true, printBackground: true });
    const DPI = 40;
    const { execFileSync } = require('child_process');
    const pre = tmp.replace(/\.pdf$/, '');
    execFileSync('pdftoppm', ['-r', String(DPI), '-gray', tmp, pre]);
    const files = fs.readdirSync(path.dirname(pre)).filter(f => f.startsWith(path.basename(pre) + '-') && f.endsWith('.pgm')).sort();
    const hmm = files.map(f => {
      const buf = fs.readFileSync(path.join(path.dirname(pre), f));
      let off = 0, fields = [];
      while (fields.length < 4) { while (/\s/.test(String.fromCharCode(buf[off]))) off++; let t = ''; while (!/\s/.test(String.fromCharCode(buf[off]))) t += String.fromCharCode(buf[off++]); fields.push(t); }
      off++;
      const W = +fields[1], H = +fields[2], px = buf.subarray(off);
      const bg = px[(H - 1) * W + 1];
      let last = 0;
      for (let y = H - 1; y >= 0 && !last; y--) for (let x = 0; x < W; x++) if (Math.abs(px[y * W + x] - bg) > 10) { last = y + 1; break; }
      fs.unlinkSync(path.join(path.dirname(pre), f));
      return last / DPI * 25.4;
    });
    fs.unlinkSync(tmp);
    if (hmm.length !== info.length) console.warn(pg, 'probe pages', hmm.length, '≠ units', info.length);
    await tag.evaluate(t => t.remove());
    const css = info.map((h, i) => `@page p${i}{size:210mm ${Math.max(60, Math.ceil((hmm[i] || 400) + 15 + 5))}mm;margin:12mm 12mm 15mm 12mm}`).join('\n') + base;
    await p.addStyleTag({ content: css });
    await p.waitForTimeout(200);
    const name = TITLES[pg];
    const out = path.join(SITE, 'pdf', name + '.pdf');
    fs.mkdirSync(path.dirname(out), { recursive: true });
    await p.pdf({
      path: out, preferCSSPageSize: true, printBackground: true, outline: true, tagged: true,
      displayHeaderFooter: true, headerTemplate: '<span></span>',
      footerTemplate: `<div style="font-size:8px;color:#888;width:100%;text-align:center;font-family:'Noto Sans CJK TC',sans-serif">IFRS 17 講義　${name}　<span class="pageNumber"></span> / <span class="totalPages"></span></div>`
    });
    console.log(pg, info.length, 'pages', (fs.statSync(out).size / 1024).toFixed(0) + 'KB');
    await p.close();
  }
  await b.close();
})();
