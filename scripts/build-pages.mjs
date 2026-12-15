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
//
// Publishing on the github.io link: set "siteUrl" in site.config.json (e.g.
// "https://specyahn-star.github.io/dada"). The sub-path build then becomes the public
// site: indexable, with canonicals, sitemap, social tags and structured data pointing
// at siteUrl, and analytics/verification tags included. Remove siteUrl (or add a
// CNAME) when the custom domain goes live.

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
const configPath = path.join(repoRoot, "site.config.json");
const config = fs.existsSync(configPath) ? JSON.parse(fs.readFileSync(configPath, "utf8")) : {};
const siteUrl = !hasCname && config.siteUrl ? config.siteUrl.replace(/\/+$/, "") : "";
const isDraft = base !== "" && !siteUrl;
const ORIGIN = "https://dadaexotics.com";
// Point absolute dadaexotics.com URLs at the published link. Page URLs get a trailing
// slash, which is the address GitHub Pages actually serves (avoids canonical → redirect).
const toSiteUrl = (text) =>
  !siteUrl
    ? text
    : text.replace(/https:\/\/dadaexotics\.com(\/[^\s"'<>)\]]*)?/g, (_, p = "") => {
        if (p === "" || p === "/") return `${siteUrl}/`;
        if (/\.[a-z0-9]{2,5}$/i.test(p) || p.endsWith("/") || p.includes("?") || p.includes("#")) return siteUrl + p;
        return `${siteUrl}${p}/`;
      });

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
  const canonical = toSiteUrl(`https://dadaexotics.com${to === "/" ? "/" : to}`);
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

// 1b. A `_redirects` file with real 301s for hosts that honour it (Cloudflare Pages,
// Netlify). GitHub Pages ignores it and serves the HTML redirects above instead.
fs.writeFileSync(
  path.join(outDir, "_redirects"),
  "# Legacy Framer URLs -> new canonical pages (301). Generated from site/redirects.json.\n" +
    Object.entries(redirects)
      .flatMap(([from, to]) => [`${from} ${to} 301`, `${from}/ ${to} 301`])
      .join("\n") +
    "\n",
);

// 1c. Launch instrumentation from site.config.json (production builds only).
const headTags = [];
if (!isDraft) {
  if (config.googleSiteVerification) headTags.push(`<meta name="google-site-verification" content="${esc(config.googleSiteVerification)}">`);
  if (config.bingSiteVerification) headTags.push(`<meta name="msvalidate.01" content="${esc(config.bingSiteVerification)}">`);
  if (config.ga4MeasurementId) {
    const id = esc(config.ga4MeasurementId);
    headTags.push(
      `<script async src="https://www.googletagmanager.com/gtag/js?id=${id}"></script>` +
        `<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag("js",new Date());gtag("config","${id}");</script>`,
    );
  }
  if (config.plausibleDomain) headTags.push(`<script defer data-domain="${esc(config.plausibleDomain)}" src="https://plausible.io/js/script.outbound-links.js"></script>`);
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
      if (base) html = html.replace(attr, `$1${base}/`);
      if (isDraft) {
        html = html.replace(/<meta name="robots" content="[^"]*">/g, "");
        html = html.replace(/<head>/, '<head><meta name="robots" content="noindex,nofollow">');
      }
      html = toSiteUrl(html);
      if (headTags.length) html = html.replace("</head>", headTags.join("") + "</head>");
      fs.writeFileSync(full, html);
      pages++;
    }
  }
}
walk(outDir);

if (isDraft) {
  // Keep the draft out of search engines entirely.
  fs.writeFileSync(path.join(outDir, "robots.txt"), "User-agent: *\nDisallow: /\n");
} else if (siteUrl) {
  // Sitemap, robots and llms.txt list the published link instead of the custom domain.
  for (const file of ["sitemap.xml", "robots.txt", "llms.txt"]) {
    const f = path.join(outDir, file);
    if (fs.existsSync(f)) fs.writeFileSync(f, toSiteUrl(fs.readFileSync(f, "utf8")));
  }
}

// 3. GitHub Pages specifics.
fs.writeFileSync(path.join(outDir, ".nojekyll"), ""); // serve the _astro/ folder
if (hasCname) fs.copyFileSync(cnamePath, path.join(outDir, "CNAME"));

console.log(
  `Built ${pages} HTML pages into ${path.relative(repoRoot, outDir)}/ ` +
    `(base: "${base || "/"}", ${isDraft ? "draft — noindex" : siteUrl ? `public on ${siteUrl}` : "production"}, ` +
    `${Object.keys(redirects).length} redirects${hasCname ? ", CNAME included" : ""}` +
    `${headTags.length ? `, ${headTags.length} analytics/verification tags` : ""})`,
);
