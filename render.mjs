import { chromium } from "playwright";
import http from "http"; import fs from "fs"; import path from "path";
const root = process.cwd();
const srv = http.createServer((q, r) => { const p = path.join(root, decodeURIComponent(q.url.split("?")[0])); if (!fs.existsSync(p)) { r.writeHead(404); return r.end(); } const ext = path.extname(p); r.writeHead(200, { "Content-Type": ext === ".js" ? "text/javascript" : ext === ".json" ? "application/json" : "text/html" }); fs.createReadStream(p).pipe(r); }).listen(0);
const port = srv.address().port;
const [outDir, spec] = process.argv.slice(2);
fs.mkdirSync(outDir, { recursive: true });
const b = await chromium.launch({ executablePath: "/usr/bin/google-chrome", args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
pg.on("console", (m) => { if (m.type() === "error") console.error("PAGE", m.text()); });
pg.on("pageerror", (e) => console.error("PAGEERR", e.message));
await pg.goto(`http://localhost:${port}/web/index.html`);
await pg.waitForFunction(() => window.ready === true, null, { timeout: 120000 });
const total = await pg.evaluate(() => window.TOTAL);
let frames = [];
for (const part of (spec || `0-${total - 1}`).split(",")) { if (part.includes("-")) { const [a, c] = part.split("-").map(Number); for (let i = a; i <= c; i++) frames.push(i); } else frames.push(Number(part)); }
const t0 = Date.now();
for (const f of frames) {
  const out = path.join(outDir, `f${String(f).padStart(4, "0")}.jpg`);
  if (process.env.RESUME && fs.existsSync(out)) continue;
  const d = await pg.evaluate((f) => { window.renderFrame(f); return document.querySelector("canvas").toDataURL("image/jpeg", 0.93); }, f);
  fs.writeFileSync(out, Buffer.from(d.split(",")[1], "base64"));
  if (f % 50 === 0) console.log(`frame ${f}/${total} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
}
console.log("done", frames.length, ((Date.now() - t0) / 1000).toFixed(1) + "s");
await b.close(); srv.close();
