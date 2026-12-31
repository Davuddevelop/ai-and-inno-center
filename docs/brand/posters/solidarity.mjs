// Poster for 31 December. Usage: node docs/brand/posters/solidarity.mjs
const { chromium } = await import('playwright').catch(() => import('/opt/node22/lib/node_modules/playwright/index.mjs'));
import fs from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
const here = fileURLToPath(new URL('.', import.meta.url));
const src = here + '../../curriculum/';
const fonts = fs.readFileSync(src + 'src/fonts.css', 'utf8').replaceAll('url(fonts/', `url(${pathToFileURL(src + 'slides/fonts/').href}`);
const logo = pathToFileURL(here + '../../../public/logo-mark.png').href;
const BLUE = '#00b5e2', RED = '#ef3340', GREEN = '#00ae65';

// A globe of dots: Azerbaijanis everywhere, joined to one point. Fixed seed so every build looks the same.
let seed = 31; const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647;
const cx = 540, cy = 455, R = 300; let dots = '', lines = '';
for (let lat = -75; lat <= 75; lat += 10) for (let lon = -90; lon <= 90; lon += 10) {
  const a = lat * Math.PI / 180, o = lon * Math.PI / 180;
  dots += `<circle cx="${cx + R * Math.cos(a) * Math.sin(o)}" cy="${cy - R * Math.sin(a)}" r="${1.2 + 1.8 * Math.cos(a) * Math.cos(o)}" fill="#f2f5ee" opacity="${.12 + .3 * Math.cos(o)}"/>`;
}
for (let i = 0; i < 18; i++) {
  const t = i / 18 * Math.PI * 2 + rnd() * .2, d = R * (.62 + rnd() * .34);
  const x = cx + d * Math.cos(t), y = cy + d * Math.sin(t), c = [BLUE, RED, GREEN][i % 3];
  lines += `<path d="M${cx} ${cy} Q${(cx + x) / 2 + (y - cy) * .18} ${(cy + y) / 2 - (x - cx) * .18} ${x} ${y}" stroke="${c}" stroke-width="2" fill="none" opacity=".8"/><circle cx="${x}" cy="${y}" r="7" fill="${c}"/>`;
}
const html = `<!doctype html><html lang="az"><meta charset="utf-8"><style>${fonts}
*{margin:0;box-sizing:border-box} body{width:1080px;height:1350px;overflow:hidden;position:relative;background:#050505;color:#f2f5ee;font-family:Geist,sans-serif;text-align:center}
svg{position:absolute;left:0;top:0} .a{position:absolute;left:60px;right:60px}
.k{font-family:'Geist Mono',monospace;font-size:22px;letter-spacing:.18em;text-transform:uppercase;color:#b9ff4b}
h1{font-family:Fraunces,serif;font-weight:500;font-size:92px;line-height:1.08} h1 em{color:#b9ff4b}
.d{font-size:31px;line-height:1.4} .e{font-size:22px;color:#a8a8a8;margin-top:14px}
.ny{font-family:Fraunces,serif;font-size:44px;font-style:italic}
.bar{position:absolute;left:0;bottom:0;width:100%;height:14px;display:flex}.bar i{flex:1}
</style><body><svg width="1080" height="1350">${dots}${lines}<circle cx="${cx}" cy="${cy}" r="62" fill="#050505" stroke="#b9ff4b" stroke-width="2"/></svg>
<img src="${logo}" style="position:absolute;left:${cx - 40}px;top:${cy - 40}px;width:80px">
<div class="a k" style="top:64px">31 dekabr</div>
<div class="a" style="top:796px"><h1>Harada olsaq da,<br><em>birik.</em></h1></div>
<div class="a d" style="top:1030px">Dünya Azərbaycanlılarının Həmrəyliyi Günü<br>və Yeni 2027-ci il mübarək!<div class="e">Happy Solidarity Day of World Azerbaijanis, and a happy New Year.</div></div>
<div class="a k" lang="en" style="top:1244px;font-size:18px">AI &amp; Innovation Center · Baku European Lyceum STEM Center</div>
<div class="bar"><i style="background:${BLUE}"></i><i style="background:${RED}"></i><i style="background:${GREEN}"></i></div></body></html>`;
const tmp = here + 'tmp.html'; fs.writeFileSync(tmp, html);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
await page.goto(pathToFileURL(tmp).href); await page.evaluate(() => document.fonts.ready);
await page.screenshot({ path: here + 'solidarity-day-2027.png' });
await browser.close(); fs.rmSync(tmp);
