// sync-github-to-md.mjs — GitHub Issue (opened) -> docs/issues/UDIS-XXX-*.md  (zero-dep, global fetch)
const { writeFileSync, readdirSync, existsSync } = await import("node:fs");
const { join, dirname } = await import("node:path");
const { fileURLToPath } = await import("node:url");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");

const issueNum =
  process.argv.find((a) => a.startsWith("--issue"))?.split("=")[1] ??
  process.argv[process.argv.indexOf("--issue") + 1];
if (!issueNum) {
  console.error("usage: node scripts/sync-github-to-md.mjs --issue <number>");
  process.exit(1);
}
const repo = process.env.GITHUB_REPOSITORY;
const token = process.env.GITHUB_TOKEN || process.env.GH_TOKEN;
if (!repo || !token) {
  console.error("sync-github-to-md: missing GITHUB_REPOSITORY or token");
  process.exit(1);
}
const gh = await (
  await fetch(`https://api.github.com/repos/${repo}/issues/${issueNum}`, {
    headers: { Authorization: `Bearer ${token}`, Accept: "application/vnd.github+json" },
  })
).json();
if (gh.message) {
  console.error("sync-github-to-md:", gh.message);
  process.exit(1);
}
function uids(dir) {
  if (!existsSync(dir)) return [];
  return readdirSync(dir).flatMap((f) => {
    const m = f.match(/UDIS-(\d+)/);
    return m ? [Number(m[1])] : [];
  });
}
const next =
  Math.max(0, ...uids(join(ROOT, "docs/issues")), ...uids(join(ROOT, "docs/issues/solved"))) + 1 ||
  1;
const uid = `UDIS-${String(next).padStart(3, "0")}`;
const slug =
  (gh.title || "untitled")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "")
    .slice(0, 50) || "issue";
const file = join(ROOT, "docs/issues", `${uid}-${slug}.md`);
const today = new Date().toISOString().slice(0, 10);
const body = `---\nuid: ${uid}\ntitle: "${(gh.title || "").replace(/"/g, "'")}"\nstatus: open\nseverity: medium\nassignee: ""\ncreated: ${today}\nupdated: ${today}\nlabels: [github]\narea: docs\n---\n\n# ${uid}: ${gh.title || ""}\n\n> Imported from GitHub issue #${issueNum} by @${gh.user?.login}. Canonical record is this file.\n\n## Problem / What happened\n\n${gh.body || "_No body provided._"}\n\n## Expected\n\n<!-- Fill in expected behavior. -->\n\n## Steps to reproduce / Scope notes\n\n<!-- Fill in. -->\n\n## Acceptance criteria\n\n- [ ] Triaged (severity + area set)\n- [ ] Assigned before fix\n\n## Solution\n\n<!-- Fill when solved. -->\n\n## Verification\n\n<!-- Checks. -->\n\n## Follow-ups\n\n<!-- Next steps. -->\n`;
writeFileSync(file, body);
console.log(`sync-github-to-md: created ${uid} from GitHub #${issueNum}`);
await fetch(`https://api.github.com/repos/${repo}/issues/${issueNum}/comments`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${token}`,
    Accept: "application/vnd.github+json",
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    body: `Tracked as \`${uid}\` → \`docs/issues/${uid}-${slug}.md\`. Work happens there; this GitHub issue mirrors it.`,
  }),
});
