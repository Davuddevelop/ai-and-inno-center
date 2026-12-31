// Poster for 31 December. Usage: node docs/brand/posters/solidarity.mjs
const { chromium } = await import('playwright').catch(() => import('/opt/node22/lib/node_modules/playwright/index.mjs'));
import fs from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
const here = fileURLToPath(new URL('.', import.meta.url));
const src = here + '../../curriculum/';
const fonts = fs.readFileSync(src + 'src/fonts.css', 'utf8').replaceAll('url(fonts/', `url(${pathToFileURL(src + 'slides/fonts/').href}`);
const logo = pathToFileURL(here + '../../../public/logo-mark.png').href;
const art = pathToFileURL(here + 'baku-night.png').href;   // generated with Higgsfield
const html = `<!doctype html><html lang="az"><meta charset="utf-8"><style>${fonts}
*{margin:0;box-sizing:border-box} body{width:1080px;height:1350px;overflow:hidden;position:relative;background:#05060c;color:#fff;font-family:Geist,sans-serif;text-align:center}
.bg{position:absolute;left:0;top:-30px;width:1080px}
.shade{position:absolute;left:0;bottom:0;width:100%;height:330px;background:linear-gradient(transparent,rgba(3,4,10,.93) 60%)}
.a{position:absolute;left:40px;right:40px;text-shadow:0 2px 16px rgba(0,0,0,.75)}
h1{font-family:Fraunces,serif;font-weight:600;font-size:86px;line-height:1.08} h1 em{color:#ffd98a}
.d{font-size:36px;line-height:1.4;font-weight:500} .e{font-size:22px;color:#c9cbd6;margin-top:12px}
.org{display:flex;justify-content:center;align-items:center;gap:14px;font-family:'Geist Mono',monospace;font-size:17px;letter-spacing:.12em;text-transform:uppercase;color:#e4e6ee}
.org img{width:38px}
</style><body><img class="bg" src="${art}"><div class="shade"></div>
<div class="a" style="top:78px"><h1>Həmrəyliyimiz<br><em>daim olsun!</em></h1></div>
<div class="a d" style="top:1122px">Dünya Azərbaycanlılarının Həmrəyliyi Günü<br>və Yeni 2027-ci il mübarək!<div class="e" lang="en">Happy Solidarity Day of World Azerbaijanis and Happy New Year</div></div>
<div class="a org" lang="en" style="top:1286px"><img src="${logo}">AI &amp; Innovation Center · Baku European Lyceum STEM Center</div></body></html>`;
const tmp = here + 'tmp.html'; fs.writeFileSync(tmp, html);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
await page.goto(pathToFileURL(tmp).href); await page.evaluate(() => document.fonts.ready);
await page.screenshot({ path: here + 'solidarity-day-2027.jpg', quality: 92 });
await browser.close(); fs.rmSync(tmp);
