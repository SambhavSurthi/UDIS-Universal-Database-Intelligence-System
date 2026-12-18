// lint-branding.mjs — zero-dependency brand-bible integrity check
//
// Verifies BRANDING.md is present, self-versioned, lists the four primaries, and has the
// evolution protocol + changelog. When app/src exists it scans UI source for hex color
// literals and fails on any hex that BRANDING.md does not document (AGENTRULES rule 13).
import { readFileSync, existsSync, readdirSync } from "node:fs";
import { join, dirname, extname } from "node:path";

import { fileURLToPath } from "node:url";
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
let errors = 0;

const HEX_RE = /#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b/g;
const norm = (h) => {
  const h6 = h.length <= 4 ? h.slice(1).replace(/./g, (c) => c + c) : h.slice(1, 7);
  return `#${h6.toLowerCase()}`;
};

const docPath = join(ROOT, "BRANDING.md");
if (!existsSync(docPath)) {
  console.error("branding: BRANDING.md missing at repo root");
  process.exit(1);
}
const doc = readFileSync(docPath, "utf8");
const mustContain = [
  "# BRANDING.md",
  "Version:",
  "## 13. Changelog",
  "#0C0E12",
  "#14171D",
  "#F4F5F7",
  "#E9A23B",
  "shadcn/ui",
  "## 12. Living-document evolution",
];
for (const s of mustContain) {
  if (!doc.includes(s)) {
    console.error(`branding: BRANDING.md does not contain "${s}"`);
    errors++;
  }
}

// Palette gate for UI code (dormant until app/ lands)
const APP_SRC = join(ROOT, "app", "src");
if (existsSync(APP_SRC)) {
  const allowed = new Set();
  for (const m of doc.matchAll(HEX_RE)) allowed.add(norm(m[0]));

  function walk(dir, out = []) {
    for (const e of readdirSync(dir, { withFileTypes: true })) {
      const p = join(dir, e.name);
      if (e.isDirectory()) walk(p, out);
      else out.push(p);
    }
    return out;
  }
  const codeExts = new Set([".css", ".scss", ".ts", ".tsx", ".html"]);
  for (const p of walk(APP_SRC)) {
    if (!codeExts.has(extname(p))) continue;
    const src = readFileSync(p, "utf8");
    for (const m of src.matchAll(HEX_RE)) {
      const h = norm(m[0]);
      if (!allowed.has(h)) {
        console.error(
          `branding: off-palette hex ${m[0]} in ${p.replace(ROOT, "")} — use BRANDING.md tokens ` +
            `or add the variation via §12 evolution protocol first`
        );
        errors++;
      }
    }
  }
}

console.log(`lint-branding: bible ok, ${errors} error(s)`);
process.exit(errors ? 1 : 0);
