// sync-issues-to-github.mjs — docs/issues/UDIS-*.md -> GitHub Issues (create/update). Skips without token.
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const repo = process.env.GITHUB_REPOSITORY;
const token = process.env.GITHUB_TOKEN || process.env.GH_TOKEN;
if (!repo || !token) {
  console.log("sync-md-to-github: no token/repo (local run) — dry-run only, nothing pushed");
  process.exit(0);
}
const headers = {
  Authorization: `Bearer ${token}`,
  Accept: "application/vnd.github+json",
  "Content-Type": "application/json",
};

function files(dir) {
  if (!existsSync(dir)) return [];
  return readdirSync(dir)
    .filter((f) => /^UDIS-\d+-.*\.md$/.test(f))
    .map((f) => join(dir, f));
}
const all = [...files(join(ROOT, "docs/issues")), ...files(join(ROOT, "docs/issues/solved"))];
console.log(`sync-md-to-github: ${all.length} issue file(s)`);
for (const p of all) {
  const src = readFileSync(p, "utf8");
  const uid = (src.match(/uid:\s*(UDIS-\d+)/) || [])[1] || p.split(/[/\\]/).pop();
  const title = (src.match(/title:\s*["']?(.*?)["']?\s*$/) || [])[1] || uid;
  const list = await (
    await fetch(`https://api.github.com/repos/${repo}/issues?state=all&per_page=100`, { headers })
  ).json();
  const found = Array.isArray(list)
    ? list.find((i) => (i.title || "").includes(uid) || (i.body || "").includes(uid))
    : null;
  const body = `Canonical: \`${p.split("docs/")[1]}\`\n\n${src.slice(0, 4000)}`;
  if (!found) {
    const r = await fetch(`https://api.github.com/repos/${repo}/issues`, {
      method: "POST",
      headers,
      body: JSON.stringify({ title: `[${uid}] ${title}`, body, labels: ["md-sync"] }),
    });
    console.log(uid, "created:", r.status);
  } else {
    const r = await fetch(`https://api.github.com/repos/${repo}/issues/${found.number}`, {
      method: "PATCH",
      headers,
      body: JSON.stringify({ title: `[${uid}] ${title}`, body }),
    });
    console.log(uid, "updated #", found.number, r.status);
  }
}
