// Prints a list of jobs to PDF with headless Chromium. Normally run by make_pdfs.py, which writes the job list.
//   node docs/curriculum/src/pdf.mjs jobs.json
// A job is { kind: 'deck' | 'page', input: '/abs/path.html', output: '/abs/path.pdf', title: 'shown in the footer' }.
//   deck: opens the deck with ?print and prints one 16:9 slide per page (the deck's own @page rule sets the size)
//   page: prints an HTML document on A4 with a footer carrying the title and page numbers
// Uses a normal 'npm i playwright'; falls back to the global install this was written against.
const { chromium } = await import('playwright').catch(() => import('/opt/node22/lib/node_modules/playwright/index.mjs'));
import fs from 'node:fs';
import { pathToFileURL } from 'node:url';

const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const browser = await chromium.launch();
let failed = 0;

for (const j of jobs) {
  const page = await browser.newPage();
  const errors = []; page.on('pageerror', e => errors.push(String(e)));
  try {
    const url = pathToFileURL(j.input).href + (j.kind === 'deck' ? '?print' : '');
    await page.goto(url);
    await page.evaluate(() => document.fonts.ready);
    await page.emulateMedia({ media: 'print' });
    if (j.kind === 'deck') {
      await page.pdf({ path: j.output, preferCSSPageSize: true, printBackground: true });
    } else {
      const footer = `<div style="font:8px 'Helvetica','Arial',sans-serif;color:#5b6b8f;width:100%;padding:0 16mm;display:flex;justify-content:space-between">
        <span>AI &amp; Innovation Center &nbsp;/&nbsp; ${esc(j.title)}</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>`;
      await page.pdf({ path: j.output, format: 'A4', printBackground: true, displayHeaderFooter: true, headerTemplate: '<span></span>', footerTemplate: footer,
        margin: { top: '16mm', bottom: '18mm', left: '16mm', right: '16mm' } });
    }
    if (errors.length) { failed++; console.log(`FAIL  ${j.output}: ${errors.join(' | ')}`); }
  } catch (e) { failed++; console.log(`FAIL  ${j.output}: ${e.message}`); }
  await page.close();
}
await browser.close();
process.exit(failed ? 1 : 0);
