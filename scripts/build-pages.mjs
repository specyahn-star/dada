#!/usr/bin/env node
// Prepares the static Dada Exotics site for GitHub Pages. No dependencies.
//
//   node scripts/build-pages.mjs [--base /dada] [--out _site]
//
// Base path:
//   * If a CNAME file exists at the repo root (custom domain), the site is served from "/".
//   * Otherwise, on GitHub Actions, it is served from "/<repo-name>" (e.g. specyahn-star.github.io/dada/).
//   * BASE_PATH env var or --base flag overrides both.
// While served from a sub-path (the draft), every page gets <meta name="robots" content="noindex">
// so the github.io preview is never indexed in place of dadaexotics.com.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const repoRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const args = process.argv.slice(2);
const flag = (name) => {
  const i = args.indexOf(name);
  return i >= 0 ? args[i + 1] : undefined;
};

const srcDir = path.join(repoRoot, "site");
const outDir = path.resolve(repoRoot, flag("--out") || "_site");
const cnamePath = path.join(repoRoot, "CNAME");
const hasCname = fs.existsSync(cnamePath) && fs.readFileSync(cnamePath, "utf8").trim() !== "";

function detectBase() {
  const explicit = flag("--base") ?? process.env.BASE_PATH;
  if (explicit !== undefined) return explicit;
  if (hasCname) return "";
  const repo = (process.env.GITHUB_REPOSITORY || "").split("/")[1] || "";
  if (!repo || repo.endsWith(".github.io")) return "";
  return `/${repo}`;
}
const base = detectBase().replace(/\/+$/, "").replace(/^(?!\/|$)/, "/");
const isDraft = base !== "";

fs.rmSync(outDir, { recursive: true, force: true });
fs.cpSync(srcDir, outDir, { recursive: true });

// 1. Legacy redirects (server 301s are not possible on GitHub Pages → instant HTML redirects).
const redirects = JSON.parse(fs.readFileSync(path.join(srcDir, "redirects.json"), "utf8"));
const redirectFiles = new Set();
const esc = (s) => s.replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;");
for (const [from, to] of Object.entries(redirects)) {
  const dir = path.join(outDir, from);
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  const target = (base + to) || "/";
  const canonical = `https://dadaexotics.com${to === "/" ? "/" : to}`;
  redirectFiles.add(path.join(dir, "index.html"));
  fs.writeFileSync(
    path.join(dir, "index.html"),
    `<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><title>Redirecting…</title>` +
      `<meta name="robots" content="noindex"><link rel="canonical" href="${esc(canonical)}">` +
      `<meta http-equiv="refresh" content="0; url=${esc(target)}">` +
      `<script>location.replace(${JSON.stringify(target)}+location.search+location.hash)</script>` +
      `</head><body><p>This page has moved to <a href="${esc(target)}">${esc(target)}</a>.</p></body></html>\n`,
  );
}

// 2. Rewrite root-relative URLs for a sub-path deployment, and mark drafts noindex.
const attr = /(\s(?:href|src|action|poster|data-src)=")\/(?!\/)/g;
let pages = 0;
function walk(dir) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) walk(full);
    else if (entry.name.endsWith(".html") && !redirectFiles.has(full)) {
      let html = fs.readFileSync(full, "utf8");
      if (isDraft) {
        html = html.replace(attr, `$1${base}/`);
        html = html.replace(/<meta name="robots" content="[^"]*">/g, "");
        html = html.replace(/<head>/, '<head><meta name="robots" content="noindex,nofollow">');
      }
      fs.writeFileSync(full, html);
      pages++;
    }
  }
}
walk(outDir);

if (isDraft) {
  // Keep the draft out of search engines entirely.
  fs.writeFileSync(path.join(outDir, "robots.txt"), "User-agent: *\nDisallow: /\n");
}

// 3. GitHub Pages specifics.
fs.writeFileSync(path.join(outDir, ".nojekyll"), ""); // serve the _astro/ folder
if (hasCname) fs.copyFileSync(cnamePath, path.join(outDir, "CNAME"));

console.log(
  `Built ${pages} HTML pages into ${path.relative(repoRoot, outDir)}/ ` +
    `(base: "${base || "/"}", ${isDraft ? "draft — noindex" : "production"}, ` +
    `${Object.keys(redirects).length} redirects${hasCname ? ", CNAME included" : ""})`,
);
