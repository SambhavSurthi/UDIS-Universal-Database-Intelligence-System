// auto-move-solved.mjs — move UDIS-XXX files referenced by a merged PR to docs/issues/solved/
import { execSync } from "node:child_process";
import { readFileSync, writeFileSync, renameSync, readdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
function sh(cmd) {
  return execSync(cmd, { cwd: ROOT, encoding: "utf8" }).trim();
}

let body = "";
try {
  body = sh("git log -1 --pretty=%B");
} catch {
  body = process.env.PR_BODY || "";
}
const refs = [...new Set([...body.matchAll(/UDIS-(\d{3,})/g)].map((m) => `UDIS-${m[1]}`))];
if (!refs.length) {
  console.log("auto-move: no UDIS-XXX refs in merge commit; nothing to do");
  process.exit(0);
}
for (const uid of refs) {
  const cand = readdirSync(join(ROOT, "docs/issues")).filter((f) => f.startsWith(uid));
  if (!cand.length) {
    console.log(`auto-move: ${uid} not found in docs/issues/ (maybe already solved)`);
    continue;
  }
  for (const f of cand) {
    const src = join(ROOT, "docs/issues", f);
    const dst = join(ROOT, "docs/issues/solved", f);
    let text = readFileSync(src, "utf8");
    if (!text.includes("status: closed")) text = text.replace(/status:\s*\w+/, "status: closed");
    if (!text.includes("## Solution"))
      text += "\n## Solution\n\nClosed via merged PR. See merge commit for details.\n";
    text = text.replace(/updated:\s*.*/, `updated: ${new Date().toISOString().slice(0, 10)}`);
    writeFileSync(src, text);
    renameSync(src, dst);
    console.log(`auto-move: ${f} -> solved/`);
  }
}
