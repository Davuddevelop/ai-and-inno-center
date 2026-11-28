// Prints build/telim.html to PDF with headless Chromium, and in the same pass records where every interactive slot and
// every link sits on its page, so build.py can turn them into real PDF fields and links.
//   node print_measure.mjs build/telim.html build/base.pdf build/layout.json
// It also checks that nothing runs past the safe area of a page (bottom 676px, right 1220px of 1280x720).
// Uses a normal 'npm i playwright'; falls back to the global install this was written against.
const { chromium } = await import('playwright').catch(() => import('/opt/node22/lib/node_modules/playwright/index.mjs'));
import fs from 'node:fs';
import { pathToFileURL } from 'node:url';

const [html, outPdf, outJson] = process.argv.slice(2);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
const errors = []; page.on('pageerror', e => errors.push(String(e))); page.on('requestfailed', r => errors.push('failed to load: ' + r.url()));
await page.goto(pathToFileURL(html).href);
await page.evaluate(() => document.fonts.ready);
await page.emulateMedia({ media: 'print' });

const layout = await page.evaluate(() => {
  const SAFE_BOTTOM = 676.5, SAFE_RIGHT = 1220.5;
  return [...document.querySelectorAll('section.slide')].map((s, index) => {
    const sr = s.getBoundingClientRect();
    const rel = e => { const r = e.getBoundingClientRect(); return [r.left - sr.left, r.top - sr.top, r.width, r.height]; };
    const fields = [...s.querySelectorAll('.fld')].map(e => ({
      kind: e.dataset.f, name: e.dataset.name, label: e.dataset.label, value: e.dataset.value || null,
      choices: e.dataset.choices || null, multiline: e.dataset.multiline === '1', size: Number(e.dataset.size) || 0, rect: rel(e) }));
    const links = [...s.querySelectorAll('a[data-goto]')].map(e => ({ to: e.dataset.goto, text: e.textContent.trim(), rect: rel(e) }));
    const over = [];
    for (const e of s.querySelectorAll('.inner *, .ph.abs, .cv-fade')) {
      if (e.closest('.pc')) continue;
      const r = e.getBoundingClientRect(); if (!r.width || !r.height) continue;
      const b = r.bottom - sr.top, rt = r.right - sr.left;
      if (e.classList.contains('cv-fade') || e.classList.contains('cv-photo')) continue;   // full-bleed art on purpose
      if (b > SAFE_BOTTOM || rt > SAFE_RIGHT) over.push({ el: e.tagName.toLowerCase() + (e.className ? '.' + String(e.className).split(' ')[0] : ''), bottom: Math.round(b), right: Math.round(rt), text: (e.textContent || '').trim().slice(0, 40) });
    }
    return { index, key: s.dataset.key, height: sr.height, fields, links, over };
  });
});

await page.pdf({ path: outPdf, preferCSSPageSize: true, printBackground: true });
fs.writeFileSync(outJson, JSON.stringify(layout));
await browser.close();

let problems = 0;
for (const p of layout) {
  if (Math.abs(p.height - 720) > 0.5) { console.log(`PAGE ${p.index + 1} ${p.key}: slide is ${p.height}px tall`); problems++; }
  if (p.over.length) { problems++; console.log(`OVER  page ${p.index + 1} ${p.key}: ` + p.over.slice(0, 3).map(o => `${o.el} bottom ${o.bottom} right ${o.right} "${o.text}"`).join(' | ')); }
}
for (const e of errors) { console.log('ERROR', e); problems++; }
console.log(`${layout.length} pages, ${layout.reduce((n, p) => n + p.fields.length, 0)} field slots, ${layout.reduce((n, p) => n + p.links.length, 0)} link slots, ${problems} problems`);
process.exit(problems ? 1 : 0);
