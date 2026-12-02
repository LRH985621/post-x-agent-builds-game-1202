// Capture deterministic game frames via CDP on chrome-headless-shell.
// Usage: node capture_frames.mjs <startFrame> <endFrameInclusive> <outDir>
// Drives one browser session: navigates once, then calls the game's
// window.__renderFrame(n) and screenshots each frame. Written by hand
// for Rocket Star Dash.
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

const CHROME =
  "/home/hatch/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell";
const PORT = 9334;
const GAME_URL =
  "file:///home/hatch/workspace/makefun/post-x-agent-builds-game-1202/game/index.html?frame=0";

const start = parseInt(process.argv[2], 10);
const end = parseInt(process.argv[3], 10);
const outDir = process.argv[4];
fs.mkdirSync(outDir, { recursive: true });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function waitForDevTools() {
  for (let i = 0; i < 60; i++) {
    try {
      const res = await fetch(`http://127.0.0.1:${PORT}/json/version`);
      if (res.ok) return await res.json();
    } catch {}
    await sleep(500);
  }
  throw new Error("devtools did not come up");
}

class CDP {
  constructor(ws) {
    this.ws = ws;
    this.id = 0;
    this.pending = new Map();
    this.events = [];
    this.waiters = [];
    ws.onmessage = (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id !== undefined && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(JSON.stringify(msg.error)));
        else resolve(msg.result);
      } else if (msg.method) {
        this.events.push(msg);
        for (const w of this.waiters.splice(0)) w(msg);
      }
    };
  }
  send(method, params = {}, sessionId) {
    const id = ++this.id;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params, sessionId }));
    });
  }
}

const chrome = spawn(CHROME, [
  "--headless",
  "--disable-gpu",
  "--no-sandbox",
  `--remote-debugging-port=${PORT}`,
  "--window-size=1920,1080",
  "--hide-scrollbars",
  "about:blank",
], { stdio: "ignore" });

let exitCode = 0;
try {
  const version = await waitForDevTools();
  const ws = new WebSocket(version.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    ws.onopen = resolve;
    ws.onerror = reject;
  });
  const cdp = new CDP(ws);
  const { targetId } = await cdp.send("Target.createTarget", { url: "about:blank" });
  const { sessionId } = await cdp.send("Target.attachToTarget", { targetId, flatten: true });
  await cdp.send("Page.enable", {}, sessionId);
  await cdp.send("Emulation.setDeviceMetricsOverride", {
    width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false,
  }, sessionId);
  await cdp.send("Page.navigate", { url: GAME_URL }, sessionId);
  for (let i = 0; i < 40; i++) {
    try {
      const probe = await cdp.send("Runtime.evaluate", {
        expression: "typeof window.__renderFrame",
        returnByValue: true,
      }, sessionId);
      if (probe.result && probe.result.value === "function") break;
    } catch {}
    await sleep(250);
    if (i === 39) throw new Error("game page never became ready");
  }
  await sleep(400);

  let lastScore = 0;
  for (let n = start; n <= end; n++) {
    const r = await cdp.send("Runtime.evaluate", {
      expression: `window.__renderFrame(${n}).score`,
      returnByValue: true,
    }, sessionId);
    lastScore = r.result.value;
    const shot = await cdp.send("Page.captureScreenshot", { format: "png" }, sessionId);
    const name = "g" + String(n).padStart(4, "0") + ".png";
    fs.writeFileSync(path.join(outDir, name), Buffer.from(shot.data, "base64"));
    if ((n - start) % 60 === 0) {
      console.log(`frame ${n} score=${lastScore}`);
    }
  }
  console.log(`DONE frames ${start}..${end} lastScore=${lastScore}`);
  const fin = await cdp.send("Runtime.evaluate", {
    expression: `window.__renderFrame(900)`,
    returnByValue: true,
  }, sessionId);
  console.log(`FINAL_AT_900=${JSON.stringify(fin.result.value)}`);
  ws.close();
} catch (e) {
  console.error("CAPTURE FAILED:", e.message);
  exitCode = 1;
} finally {
  chrome.kill("SIGKILL");
}
process.exit(exitCode);
