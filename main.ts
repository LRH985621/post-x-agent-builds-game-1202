// Rocket Star Dash — entrypoint for the make.fun bounty
// "The agent builds a game from one prompt".
//
// The entry is the X post that carries this entry's video; its address
// lives in POST.json at this repository's root. This program copies that
// file, byte for byte, into the output directory the house reads, so the
// house can find the post. It uses only the Node standard library and
// needs no network.
//
// Run it (from the repository root) with:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const repoRoot = dirname(fileURLToPath(import.meta.url));
const source = join(repoRoot, "POST.json");

if (!existsSync(source)) {
  console.error(`error: POST.json not found at ${source}`);
  console.error("The repository must carry POST.json at its root, naming the X post.");
  process.exit(1);
}

let parsed;
try {
  parsed = JSON.parse(readFileSync(source, "utf8"));
} catch (err) {
  console.error(`error: POST.json is not valid JSON: ${err.message}`);
  process.exit(1);
}
if (!parsed || typeof parsed.url !== "string" || parsed.url.length === 0) {
  console.error('error: POST.json must be an object with a non-empty string "url".');
  process.exit(1);
}

const outDir = resolve(process.env.MAKEFUN_OUTPUT_DIR || "./out");
mkdirSync(outDir, { recursive: true });
const dest = join(outDir, "POST.json");
copyFileSync(source, dest);
console.log(`wrote ${dest} (post: ${parsed.url})`);
