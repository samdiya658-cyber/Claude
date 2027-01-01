// Model pages: node models.mjs PHOTO_DIR OUT_DIR  -> page_N.png (see-through hole for the photo) and grid.png
import { createRequire } from "module"; import fs from "fs"; import path from "path";
const require = createRequire((process.env.PLAYWRIGHT_DIR || process.cwd()) + "/"); const { chromium } = require("playwright");
const [dir, out] = process.argv.slice(2), F = fs.readdirSync(dir).filter(f => /\.jpg$/.test(f)).sort(), img = f => "data:image/jpeg;base64," + fs.readFileSync(path.join(dir, f)).toString("base64");
const font = `<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700&display=block">`;
const css = `*{box-sizing:border-box;margin:0}body{width:1920px;height:1080px;font-family:Inter,"Noto Sans",sans-serif;color:#1e1e1e;overflow:hidden}`;
const b = await chromium.launch(fs.existsSync("/opt/pw-browsers/chromium") ? { executablePath: "/opt/pw-browsers/chromium" } : {}), p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
for (let i = 0; i < F.length; i++) {
  await p.setContent(`${font}<style>${css}.hole{position:absolute;left:860px;top:60px;width:960px;height:960px;border-radius:28px;box-shadow:0 0 0 3000px #f3ece3}
  .t{position:absolute;left:110px;top:0;width:640px;height:1080px;display:flex;flex-direction:column;justify-content:center}.k{align-self:flex-start;background:#765a43;color:#fff;font-weight:600;font-size:30px;padding:12px 22px;border-radius:6px}
  h1{font-size:78px;line-height:1.1;font-weight:700;letter-spacing:-.02em;margin:34px 0 44px}.d{display:flex;gap:14px}.d i{width:44px;height:8px;border-radius:4px;background:#d8cabb}.d i.on{background:#765a43}</style>
  <div class=hole></div><div class=t><div class=k>More designs</div><h1>All these models assemble the same way</h1><div class=d>${F.map((_, k) => `<i class="${k == i ? "on" : ""}"></i>`).join("")}</div></div>`);
  await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: `${out}/page_${i + 1}.png`, omitBackground: true });
}
await p.setContent(`${font}<style>${css}body{background:#f3ece3;padding:54px 90px;text-align:center}h1{font-size:58px;font-weight:700;letter-spacing:-.02em;margin-bottom:38px}.g{display:grid;grid-template-columns:repeat(4,1fr);gap:26px 30px}.g div{height:422px;border-radius:20px;overflow:hidden}.g img{width:100%;height:100%;object-fit:cover;object-position:50% 50%}</style>
<h1>All these models assemble the same way</h1><div class=g>${F.map(f => `<div><img src="${img(f)}"></div>`).join("")}</div>`);
await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode())); }); await p.screenshot({ path: `${out}/grid.png` }); await b.close();
