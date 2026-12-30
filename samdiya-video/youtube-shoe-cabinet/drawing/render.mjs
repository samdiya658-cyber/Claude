// node render.mjs BUNDLE.js OUTDIR FROM TO FPS [WIDTH HEIGHT]   writes frame_00000.jpg ... (needs PLAYWRIGHT_DIR)
import { createRequire } from "node:module"; import fs from "node:fs"; const { chromium } = createRequire(process.env.PLAYWRIGHT_DIR + "/x.js")("playwright");
const [, , js, out, a, b, fps, w = 1920, h = 1080] = process.argv; fs.mkdirSync(out, { recursive: true });
const br = await chromium.launch({ executablePath: "/opt/pw-browsers/chromium", args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }); const p = await br.newPage({ viewport: { width: +w, height: +h } });
p.on("pageerror", e => { console.error(String(e)); process.exit(1); }); await p.setContent("<style>body{margin:0;overflow:hidden}</style><body></body>"); await p.addScriptTag({ path: js }); await p.waitForFunction("window.ready");
for (let i = Math.round(a * fps); i < Math.round(b * fps); i++) { const d = await p.evaluate(t => { draw(t); return document.querySelector("canvas").toDataURL("image/jpeg", .95); }, i / fps + 1e-4); fs.writeFileSync(`${out}/frame_${String(i).padStart(5, "0")}.jpg`, Buffer.from(d.slice(23), "base64")); }
await br.close();
