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
.bg{position:absolute;left:0;top:0;width:1080px}
.shade{position:absolute;left:0;bottom:0;width:100%;height:470px;background:linear-gradient(transparent,rgba(3,4,10,.9) 38%,#03040a)}
.a{position:absolute;left:40px;right:40px;text-shadow:0 2px 16px rgba(0,0,0,.8)}
.logo{position:absolute;left:470px;top:42px;width:140px}
.name{font-family:Fraunces,serif;font-weight:600;font-size:64px;line-height:1.1}
.sub{font-family:'Geist Mono',monospace;font-size:21px;letter-spacing:.14em;text-transform:uppercase;color:#b9ff4b;margin-top:10px}
h1{font-family:Fraunces,serif;font-weight:600;font-size:72px;line-height:1.1;color:#ffd98a}
.d{font-size:33px;line-height:1.4;font-weight:500} .e{font-size:21px;color:#c9cbd6}
</style><body><img class="bg" src="${art}"><div class="shade"></div>
<img class="logo" src="${logo}">
<div class="a" lang="en" style="top:196px"><div class="name">AI &amp; Innovation Center</div><div class="sub">Baku European Lyceum STEM Center</div></div>
<div class="a" style="top:1058px"><h1><em>Həmrəyliyimiz daim olsun!</em></h1></div>
<div class="a d" style="top:1166px">Dünya Azərbaycanlılarının Həmrəyliyi Günü<br>və Yeni 2027-ci il mübarək!</div>
<div class="a e" lang="en" style="top:1286px">Happy Solidarity Day of World Azerbaijanis and Happy New Year</div></body></html>`;
const tmp = here + 'tmp.html'; fs.writeFileSync(tmp, html);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
await page.goto(pathToFileURL(tmp).href); await page.evaluate(() => document.fonts.ready);
await page.screenshot({ path: here + 'solidarity-day-2027.jpg', quality: 92 });
await browser.close(); fs.rmSync(tmp);
