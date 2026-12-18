// lint-issues.mjs — zero-dependency frontmatter + lifecycle linter for docs/issues/UDIS-*.md
import { readdirSync, readFileSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const args = process.argv.slice(2);
const staleDays = Number(
  (args.find((a) => a.startsWith("--stale-days")) || "").split("=")[1] ??
    args[args.indexOf("--stale-days") + 1] ??
    30
);
const DIRS = [join(ROOT, "docs/issues"), join(ROOT, "docs/issues/solved")];
const REQUIRED = [
  "uid",
  "title",
  "status",
  "severity",
  "assignee",
  "created",
  "updated",
  "labels",
  "area",
];
const STATUS = new Set(["open", "in_progress", "review", "closed"]);
const SEV = new Set(["critical", "high", "medium", "low", "info"]);

let errors = 0;
let files = [];
for (const d of DIRS) {
  if (!existsSync(d)) continue;
  for (const f of readdirSync(d)) {
    if (!/^UDIS-\d+-.*\.md$/.test(f)) {
      if (f.endsWith(".md") && !["README.md", "TEMPLATE.md"].includes(f)) {
        console.error(`issues: bad filename ${f} (want UDIS-XXX-kebab.md)`);
        errors++;
      }
      continue;
    }
    files.push(join(d, f));
  }
}

function fm(src) {
  const m = src.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  if (!m) return null;
  const out = {};
  for (const line of m[1].split(/\r?\n/)) {
    const i = line.indexOf(":");
    if (i < 0) continue;
    out[line.slice(0, i).trim()] = line.slice(i + 1).trim();
  }
  return out;
}

const seen = new Map();
for (const p of files) {
  const src = readFileSync(p, "utf8");
  const meta = fm(src);
  const base = p.split(/[/\\]/).pop();
  if (!meta) {
    console.error(`issues: ${base}: missing frontmatter`);
    errors++;
    continue;
  }
  for (const k of REQUIRED) {
    if (!(k in meta)) {
      console.error(`issues: ${base}: missing '${k}'`);
      errors++;
    }
  }
  const uid = (meta.uid || "").replace(/["']/g, "");
  if (!/^UDIS-\d{3,}$/.test(uid)) {
    console.error(`issues: ${base}: bad uid '${meta.uid}'`);
    errors++;
  }
  if (!base.startsWith(uid)) {
    console.error(`issues: ${base}: filename must start with uid ${uid}`);
    errors++;
  }
  if (seen.has(uid)) {
    console.error(`issues: duplicate uid ${uid} (${base} vs ${seen.get(uid)})`);
    errors++;
  }
  seen.set(uid, base);
  const status = (meta.status || "").replace(/["']/g, "");
  if (!STATUS.has(status)) {
    console.error(`issues: ${base}: bad status '${meta.status}'`);
    errors++;
  }
  const sev = (meta.severity || "").replace(/["']/g, "");
  if (!SEV.has(sev)) {
    console.error(`issues: ${base}: bad severity '${meta.severity}'`);
    errors++;
  }
  const assignee = (meta.assignee || "").replace(/["']/g, "");
  if ((status === "in_progress" || status === "review") && !assignee) {
    console.error(`issues: ${base}: status ${status} requires assignee`);
    errors++;
  }
  const inSolved = p.includes("solved");
  if (inSolved && status !== "closed") {
    console.error(`issues: ${base}: in solved/ but status != closed`);
    errors++;
  }
  if (!inSolved && status === "closed") {
    console.error(`issues: ${base}: status closed but not in solved/ (git mv it)`);
    errors++;
  }
  if (!src.includes("## Solution") && status === "closed") {
    console.error(`issues: ${base}: closed without ## Solution`);
    errors++;
  }
  if (meta.updated) {
    const upd = new Date(String(meta.updated).replace(/["']/g, ""));
    const days = (Date.now() - upd.getTime()) / 864e5;
    if (days > staleDays && (status === "open" || status === "in_progress")) {
      console.warn(`issues: ${base}: stale ${Math.floor(days)}d (status=${status})`);
    }
  }
}

if (!existsSync(join(ROOT, "docs/issues/README.md"))) {
  console.error("issues: docs/issues/README.md missing");
  errors++;
}
console.log(`lint-issues: ${files.length} file(s), ${errors} error(s)`);
process.exit(errors ? 1 : 0);
