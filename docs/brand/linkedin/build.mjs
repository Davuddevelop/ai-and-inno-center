// Renders the LinkedIn banners. Usage: node docs/brand/linkedin/build.mjs
const { chromium } = await import('playwright').catch(() => import('/opt/node22/lib/node_modules/playwright/index.mjs'));
import fs from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
const here = fileURLToPath(new URL('.', import.meta.url));
const src = here + '../../curriculum/';
const fonts = fs.readFileSync(src + 'src/fonts.css', 'utf8').replaceAll('url(fonts/', `url(${pathToFileURL(src + 'slides/fonts/').href}`);
const logo = pathToFileURL(here + '../../../public/logo-mark.png').href;
// name, width, height, mark size, headline size. The lower left stays empty: LinkedIn puts the page logo / photo there.
const sizes = [['company-page', 2100, 350, 120, 76], ['personal-profile', 1584, 396, 104, 62]];
const browser = await chromium.launch();
for (const [name, w, h, mark, head] of sizes) {
  const html = `<!doctype html><meta charset="utf-8"><style>${fonts}
  *{margin:0;box-sizing:border-box} body{width:${w}px;height:${h}px;overflow:hidden;background:#0a1226;color:#f2f5ee;font-family:Geist,sans-serif;position:relative}
  .grid{position:absolute;inset:0;background-image:linear-gradient(rgba(185,255,75,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(185,255,75,.07) 1px,transparent 1px);background-size:44px 44px;-webkit-mask-image:linear-gradient(90deg,#000,transparent 55%)}
  .c{position:absolute;right:${Math.round(w * .05)}px;top:0;bottom:0;display:flex;align-items:center;gap:40px}
  .k{font-family:'Geist Mono',monospace;font-size:19px;letter-spacing:.16em;text-transform:uppercase;color:#b9ff4b}
  h1{font-family:Fraunces,serif;font-weight:500;font-size:${head}px;line-height:1.08;margin:10px 0 12px;white-space:nowrap} h1 em{color:#b9ff4b}
  p{font-size:22px;color:#aab6cf} img{width:${mark}px}
  </style><div class="grid"></div><div class="c"><div><div class="k">AI &amp; Innovation Center</div><h1>We don’t just study AI. <em>We build it.</em></h1><p>Baku European Lyceum STEM Center · Baku, Azerbaijan</p></div><img src="${logo}"></div>`;
  fs.writeFileSync(here + name + '.html', html);
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2 });
  await page.goto(pathToFileURL(here + name + '.html').href);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: here + name + '.png' });
  const box = await page.locator('.c').boundingBox();
  console.log(name, `${w * 2}x${h * 2}`, 'text starts at x =', Math.round(box.x), 'of', w);
  await page.close();
  fs.rmSync(here + name + '.html');
}
await browser.close();
