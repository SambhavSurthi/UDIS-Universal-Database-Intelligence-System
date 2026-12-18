// lint-docs.mjs — zero-dependency docs integrity check
import { readFileSync, existsSync, readdirSync } from "node:fs";
import { join, dirname, resolve } from "node:path";

import { fileURLToPath } from "node:url";
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
let errors = 0;

const REQUIRED = [
  "AGENTS.md",
  "AGENTRULES.md",
  "BRANDING.md",
  "README.md",
  "UDIS_PRD.md",
  "docs/NAVIGATION.md",
  "docs/agent-logs/README.md",
  "docs/agent-logs/CONTRIBUTORS.md",
  "docs/agent-logs/KNOWN_ISSUES.md",
  "docs/issues/README.md",
  "docs/issues/TEMPLATE.md",
  "docs/audits/README.md",
  "docs/audits/TEMPLATE.md",
  "docs/plans/README.md",
  "docs/plans/TEMPLATE.md",
  "docs/runbooks/README.md",
  "docs/runbooks/TEMPLATE.md",
  "docs/user-guide/README.md",
  "docs/user-guide/TEMPLATE.md",
  ".github/pull_request_template.md",
];
for (const f of REQUIRED) {
  if (!existsSync(join(ROOT, f))) {
    console.error(`docs: required file missing: ${f}`);
    errors++;
  }
}

// collect md files, verify relative links resolve
function mdFiles(dir, out = []) {
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    if (e.name === "node_modules" || e.name === ".git") continue;
    const p = join(dir, e.name);
    if (e.isDirectory()) mdFiles(p, out);
    else if (e.name.endsWith(".md")) out.push(p);
  }
  return out;
}

const files = mdFiles(ROOT).filter((p) => !p.includes("node_modules") && !p.includes("solved"));
const linkRe = /\[([^\]]*)\]\(([^)]+)\)/g;
for (const f of files) {
  const src = readFileSync(f, "utf8");
  let m;
  while ((m = linkRe.exec(src))) {
    const target = m[2].split("#")[0].trim();
    if (
      !target ||
      target.startsWith("http") ||
      target.startsWith("mailto:") ||
      target.startsWith("<")
    )
      continue;
    const abs = resolve(dirname(f), target);
    if (!existsSync(abs)) {
      console.error(`docs: broken link in ${f.replace(ROOT, "")}: ${m[2]}`);
      errors++;
    }
  }
}

// NAVIGATION must mention each docs area
const nav = existsSync(join(ROOT, "docs/NAVIGATION.md"))
  ? readFileSync(join(ROOT, "docs/NAVIGATION.md"), "utf8")
  : "";
for (const area of ["agent-logs", "issues", "audits", "plans", "runbooks", "user-guide"]) {
  if (!nav.includes(area)) {
    console.error(`docs: NAVIGATION.md does not mention docs/${area}`);
    errors++;
  }
}
console.log(`lint-docs: ${files.length} md file(s), ${errors} error(s)`);
process.exit(errors ? 1 : 0);
