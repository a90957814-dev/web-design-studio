// 시안 창. 설치할 것 없이 Node만 있으면 된다. 내 PC(127.0.0.1)에서만 열리고 주소에 열쇠가 있어야 보인다.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";

const [cmd, dirArg, roundArg] = process.argv.slice(2);
if (!["start", "wait", "stop"].includes(cmd) || !dirArg) { console.error("쓰는 법: preview.mjs start|wait|stop <작업 폴더> [라운드]"); process.exit(2); }
const dir = path.resolve(dirArg), here = path.dirname(fileURLToPath(import.meta.url));
const at = (...p) => path.join(dir, ...p);
const readJson = (f, d) => { try { return JSON.parse(fs.readFileSync(f, "utf8")); } catch { return d; } };
const info = () => readJson(at("server.json"), null);
async function alive() {
  const s = info(); if (!s) return null;
  try { const r = await fetch(`http://127.0.0.1:${s.port}/ping?key=${s.key}`, { signal: AbortSignal.timeout(1500) }); return (await r.text()) === dir ? s : null; } catch { return null; }
}
const choices = () => { try { return fs.readFileSync(at("choices.jsonl"), "utf8").trim().split("\n").filter(Boolean).map(l => JSON.parse(l)); } catch { return []; } };

if (cmd === "stop") {
  const s = await alive();
  if (s) await fetch(`http://127.0.0.1:${s.port}/stop`, { method: "POST", headers: { "x-key": s.key } }).catch(() => {});
  console.log(s ? "시안 창을 껐어요." : "켜진 시안 창이 없어요."); process.exit(0);
}
if (cmd === "wait") {
  const round = Number(roundArg), until = Date.now() + 25 * 60e3;
  for (;;) {
    const hit = choices().filter(c => c.round === round).at(-1);
    if (hit) { console.log(JSON.stringify(hit)); process.exit(0); }
    if (Date.now() > until) { console.log('{"timeout":true}'); process.exit(0); }
    await new Promise(r => setTimeout(r, 500));
  }
}

/* start */
fs.mkdirSync(at("refs"), { recursive: true });
const old = await alive();
if (old) {
  const n = Number(await (await fetch(`http://127.0.0.1:${old.port}/viewers?key=${old.key}`)).text());
  console.log(`이미 켜져 있어요: ${old.url}`);
  if (!n && !process.env.DESIGN_STUDIO_NO_OPEN) { const p = open(old.url); console.log("닫힌 창을 다시 열었어요."); if (p) await new Promise(r => p.on("exit", r).on("error", () => setTimeout(r, 500))); }
  process.exit(0);
}
const key = crypto.randomBytes(18).toString("hex");
const TYPES = { ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".gif": "image/gif", ".svg": "image/svg+xml", ".avif": "image/avif", ".woff2": "font/woff2" };
const IMG = /\.(png|jpe?g|webp|gif|avif)$/i;
const clients = new Set(); let last = Date.now(), port;
const stamp = f => { try { return fs.statSync(at(String(f))).mtimeMs; } catch { return 0; } };
const refs = () => { try { return fs.readdirSync(at("refs")).filter(f => IMG.test(f)).slice(0, 12); } catch { return []; } };
const view = () => { const s = readJson(at("state.json"), {}); return { round: s.round ?? 0, question: s.question ?? "", options: (s.options ?? []).slice(0, 2).map(o => ({ ...o, v: stamp(o.file) })), decided: s.decided ?? [], refs: refs(), palette: readJson(at("palette.json"), {}), picked: choices().filter(c => c.round === s.round).at(-1) ?? null }; };
const push = () => { const d = `data: ${JSON.stringify(view())}\n\n`; for (const c of clients) c.write(d); };
// 작업 폴더 안의 파일만 준다. 바로가기를 따라가 밖으로 나가는 것도 막는다.
function inside(rel) { try { const f = fs.realpathSync(at(rel)), root = fs.realpathSync(dir); return f.startsWith(root + path.sep) && fs.statSync(f).isFile() ? f : null; } catch { return null; } }
const same = v => typeof v === "string" && v.length === key.length && crypto.timingSafeEqual(Buffer.from(v), Buffer.from(key));
const body = req => new Promise((ok, no) => { let b = ""; req.on("data", c => { b += c; if (b.length > 2e4) { no(new Error("too big")); req.destroy(); } }); req.on("end", () => ok(b)); });

const server = http.createServer(async (req, res) => {
  const u = new URL(req.url, "http://127.0.0.1"), send = (c, t, b) => { res.writeHead(c, { "content-type": t, "cache-control": "no-store", "referrer-policy": "no-referrer", "x-content-type-options": "nosniff" }); res.end(b); };
  const self = `http://127.0.0.1:${port}`;
  if (req.headers.host !== `127.0.0.1:${port}`) return send(403, "text/plain", "no");
  // 시안 파일 주소에도 열쇠가 들어 있어 다른 탭에서 추측해 열 수 없다.
  const m = u.pathname.match(/^\/f\/([0-9a-f]+)\/(.+)$/);
  if (m) {
    const rel = decodeURIComponent(m[2]), ext = path.extname(rel).toLowerCase(), f = same(m[1]) && TYPES[ext] && inside(rel);
    if (!f) return send(404, "text/plain", "없는 파일이에요");
    if (IMG.test(rel)) res.setHeader("access-control-allow-origin", self);
    return send(200, TYPES[ext], fs.readFileSync(f));
  }
  if (!same(req.headers["x-key"] ?? u.searchParams.get("key"))) return send(403, "text/plain; charset=utf-8", "주소 끝의 key까지 넣어 열어 주세요.");
  last = Date.now();
  if (req.method === "GET") {
    if (u.pathname === "/") return send(200, TYPES[".html"], fs.readFileSync(path.join(here, "shell.html")));
    if (u.pathname === "/ping") return send(200, "text/plain; charset=utf-8", dir);
    if (u.pathname === "/viewers") return send(200, "text/plain", String(clients.size));
    if (u.pathname === "/events") { res.writeHead(200, { "content-type": "text/event-stream", "cache-control": "no-store" }); clients.add(res); req.on("close", () => clients.delete(res)); res.write(`data: ${JSON.stringify(view())}\n\n`); return; }
  }
  if (req.method === "POST") {
    if (req.headers.origin && req.headers.origin !== self) return send(403, "text/plain", "no");
    if (u.pathname === "/stop") { send(200, "text/plain", "ok"); return close(); }
    let d; try { d = JSON.parse(await body(req)); } catch { return send(400, "text/plain", "bad"); }
    if (u.pathname === "/choose") {
      const s = view(); if (d.round !== s.round || !(d.id === "none" || s.options.some(o => o.id === d.id))) return send(409, "text/plain", "old round");
      fs.appendFileSync(at("choices.jsonl"), JSON.stringify({ round: d.round, id: d.id, note: String(d.note ?? "").slice(0, 2000) }) + "\n"); push(); return send(200, "text/plain", "ok");
    }
    if (u.pathname === "/palette" && refs().includes(d.file) && Array.isArray(d.colors)) {
      const all = readJson(at("palette.json"), {}); all[d.file] = d.colors.slice(0, 8).filter(c => /^#[0-9a-f]{6}$/.test(c.hex)).map(c => ({ hex: c.hex, share: Number(c.share) || 0 }));
      fs.writeFileSync(at("palette.json"), JSON.stringify(all, null, 2)); push(); return send(200, "text/plain", "ok");
    }
  }
  send(404, "text/plain", "없어요");
});
function close() { for (const c of clients) c.write("event: bye\ndata: 1\n\n"); if (info()?.key === key) try { fs.unlinkSync(at("server.json")); } catch {} setTimeout(() => process.exit(0), 200); }
let t; fs.watch(dir, { recursive: process.platform !== "linux" }, (_, f) => { if (/server\.json|choices\.jsonl|palette\.json/.test(f ?? "")) return; clearTimeout(t); t = setTimeout(push, 120); });
if (process.platform === "linux") fs.watch(at("refs"), () => { clearTimeout(t); t = setTimeout(push, 120); });
setInterval(() => { if (Date.now() - last > 2 * 3600e3) close(); }, 60e3).unref();
setInterval(() => { for (const c of clients) c.write(": 살아 있음\n\n"); }, 20e3).unref();
process.on("SIGINT", close); process.on("SIGTERM", close);
server.listen(0, "127.0.0.1", () => {
  port = server.address().port; const url = `http://127.0.0.1:${port}/?key=${key}`;
  fs.writeFileSync(at("server.json"), JSON.stringify({ port, key, url, pid: process.pid }, null, 2));
  console.log(`시안 창 주소: ${url}`); if (!process.env.DESIGN_STUDIO_NO_OPEN) open(url);
});

// 윈도우와 맥에서는 화면 오른쪽 절반에 창 하나로 띄운다. 안 되면 평소 쓰는 브라우저로 연다.
function open(url) {
  const run = (bin, args) => { const p = spawn(bin, args, { detached: true, stdio: "ignore" }); p.on("error", () => {}); p.unref(); };
  if (process.platform === "win32") {
    const env = process.env, bin = [env.ProgramFiles, env["ProgramFiles(x86)"], env.LOCALAPPDATA].filter(Boolean).flatMap(b => [path.join(b, "Google/Chrome/Application/chrome.exe"), path.join(b, "Microsoft/Edge/Application/msedge.exe")]).find(f => fs.existsSync(f));
    if (!bin) return run("rundll32.exe", ["url.dll,FileProtocolHandler", url]);
    const p = spawn("powershell.exe", ["-NoProfile", "-Command", "& ([scriptblock]::Create($env:DS_PS))"], { stdio: "ignore", windowsHide: true, env: { ...env, DS_PS: fs.readFileSync(path.join(here, "window.ps1"), "utf8"), DS_BIN: bin, DS_URL: `${url}&side=1`, DS_TITLE: "디자인 시안" } });
    p.on("error", () => run("rundll32.exe", ["url.dll,FileProtocolHandler", url]));
    return p;
  }
  if (process.platform === "darwin") {
    const p = spawn("osascript", ["-l", "JavaScript", path.join(here, "window.js"), `${url}&side=1`], { stdio: "ignore" });
    p.on("error", () => run("open", [url])); p.on("exit", c => { if (c !== 0) run("open", [url]); });
    return p;
  }
  run("xdg-open", [url]);
}
