// lint-logs.mjs — zero-dependency session-log linter
import { readdirSync, readFileSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const LOGROOT = join(ROOT, "docs/agent-logs");
let errors = 0;

const HEADER = /^## \d{4}-\d{2}-\d{2} \d{2}:\d{2} \| agent: \S+ \| tool: \S+ \| model: \S+\s*$/;
const SECTIONS = [
  "**Task:**",
  "**Actions:**",
  "**Files changed:**",
  "**Commits:**",
  "**Verification:**",
  "**Follow-ups:**",
];

function walk(dir, out = []) {
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    const p = join(dir, e.name);
    if (e.isDirectory()) walk(p, out);
    else if (/^\d{4}-\d{2}-\d{2}-\d{4}\.md$/.test(e.name)) out.push(p);
    else if (
      e.name.endsWith(".md") &&
      !["README.md", "CONTRIBUTORS.md", "KNOWN_ISSUES.md"].includes(e.name)
    ) {
      console.error(`logs: bad session filename ${p} (want YYYY-MM-DD-HHmm.md)`);
      errors++;
    }
  }
  return out;
}

if (!existsSync(LOGROOT)) {
  console.error("logs: docs/agent-logs/ missing");
  process.exit(1);
}
const files = walk(LOGROOT);
for (const p of files) {
  const rel = p.split(/[/\\]/).slice(-2).join("/");
  const src = readFileSync(p, "utf8");
  const first = src.split("\n")[0].trim();
  if (!HEADER.test(first)) {
    console.error(
      `logs: ${rel}: bad header (want '## YYYY-MM-DD HH:mm | agent: x | tool: y | model: z')`
    );
    errors++;
  } else {
    const d = first.match(/## (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})/);
    const fname = p.split(/[/\\]/).pop().replace(".md", ""); // YYYY-MM-DD-HHmm
    const want = `${d[1]}-${d[2].replace(":", "")}`;
    if (fname !== want) {
      console.error(`logs: ${rel}: filename ${fname} != header date ${want}`);
      errors++;
    }
  }
  for (const s of SECTIONS) {
    if (!src.includes(s)) {
      console.error(`logs: ${rel}: missing section ${s}`);
      errors++;
    }
  }
  if (/sk-|ghp_|xoxb-|AKIA|secret/i.test(src)) {
    console.warn(`logs: ${rel}: possible secret pattern — verify redaction`);
  }
}
for (const req of ["README.md", "CONTRIBUTORS.md", "KNOWN_ISSUES.md"]) {
  if (!existsSync(join(LOGROOT, req))) {
    console.error(`logs: docs/agent-logs/${req} missing`);
    errors++;
  }
}
console.log(`lint-logs: ${files.length} session(s), ${errors} error(s)`);
process.exit(errors ? 1 : 0);
