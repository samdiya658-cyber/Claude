// Renders title, step-caption and end cards as 1920x1080 PNGs (transparent where footage shows).
// node cards.mjs cards.json OUTDIR   (PLAYWRIGHT_DIR may point at a node_modules folder holding playwright)
import { createRequire } from "node:module"; import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url));
const { chromium } = createRequire((process.env.PLAYWRIGHT_DIR ?? here) + "/x.js")("playwright");
const logo = "data:image/png;base64," + fs.readFileSync(path.join(here, "../public/img/logo-full.png"), "base64");
const [, , input, out] = process.argv; const cards = JSON.parse(fs.readFileSync(input, "utf8")); fs.mkdirSync(out, { recursive: true });
const esc = s => String(s).replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);
const body = {
  title: c => `<div class="title"><h1>${esc(c.text)}</h1><p>${esc(c.sub)}</p></div>`,
  step: c => `<div class="step ${esc(c.pos ?? "")}"><b>${esc(c.badge ?? `Step ${c.number}`)}</b><span>${esc(c.text)}</span></div>`,
  label: c => `<div class="label" style="left:${+c.x}px;top:${+c.y}px">${esc(c.text)}</div>`,
  ring: () => `<div class="ring"></div>`,
  end: c => `<div class="end"><img src="${logo}"><h2>${esc(c.text)}</h2></div>`,
};
const css = `*{box-sizing:border-box;margin:0}body{width:1920px;height:1080px;overflow:hidden;font-family:Inter,"Noto Sans Devanagari",sans-serif;color:#fff}
.title{position:absolute;inset:auto 0 0;padding:260px 110px 90px;background:linear-gradient(transparent,#1e1e1ee0)}h1{font:600 92px/1.08 "Playfair Display",serif;max-width:1400px}.title p{font-size:40px;margin-top:22px}
.step{position:absolute;left:96px;bottom:84px;max-width:1500px;display:flex;border-radius:10px;overflow:hidden;font-size:46px;line-height:1.25}.step b{background:#765a43;padding:24px 32px;white-space:nowrap;font-weight:600}.step span{background:#1e1e1eeb;padding:24px 36px;font-weight:500}
.label{position:absolute;transform:translate(-50%,-50%);background:#765a43;color:#fff;border:2px solid #fff;border-radius:8px;padding:9px 18px;font-size:44px;font-weight:600;white-space:nowrap}
.step.right{left:auto;right:96px}.step.top{bottom:auto;top:72px}
.step.side,.step.sideright{flex-direction:column;left:60px;bottom:auto;top:72px;max-width:520px}.step.sideright{left:auto;right:60px;top:auto;bottom:120px;max-width:460px}.step.side b,.step.sideright b{padding:16px 32px}
.ring{position:absolute;left:25px;top:25px;width:150px;height:150px;border-radius:50%;border:9px solid #e8542f;box-shadow:0 0 0 3px #fff,inset 0 0 0 3px #fff}
.end{position:absolute;inset:0;background:#fff;color:#1e1e1e;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:90px}.end img{width:900px}h2{font:600 72px "Playfair Display",serif}`;
const b = await chromium.launch(fs.existsSync("/opt/pw-browsers/chromium") ? { executablePath: "/opt/pw-browsers/chromium" } : {});
const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
for (const c of cards) {
  await p.setContent(`<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@500;600&family=Noto+Sans+Devanagari:wght@500;600&family=Playfair+Display:wght@600&display=block"><style>${css}</style>${body[c.type](c)}`, { waitUntil: "load" });
  if (!await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode())); return document.fonts.size > 0; })) throw new Error("fonts did not load");
  await p.screenshot({ path: path.join(out, c.id + ".png"), omitBackground: true });
}
await b.close(); console.log(cards.length + " cards");
