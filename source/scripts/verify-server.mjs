import { spawn } from "node:child_process";
import assert from "node:assert/strict";
import fs from "node:fs";

const child = spawn(process.execPath, ["server.mjs"], {
  env: { ...process.env, PORT: "0" },
  stdio: ["ignore", "pipe", "pipe"],
});
let buffer = "";
try {
  const port = await new Promise((resolve, reject) => {
    const timer = setTimeout(
      () => reject(new Error("Server readiness timeout")),
      10000,
    );
    child.once("error", reject);
    child.stdout.on("data", (chunk) => {
      buffer += chunk;
      const match = buffer.match(/ready on port (\d+)/);
      if (match) {
        clearTimeout(timer);
        resolve(Number(match[1]));
      }
    });
    child.stderr.on("data", (chunk) => process.stderr.write(chunk));
  });
  const base = `http://127.0.0.1:${port}`;
  for (const route of [
    "/",
    "/strains",
    "/blue-lobster",
    "/scotty-og",
    "/drops",
    "/stockists",
    "/faq",
    "/wholesale",
  ]) {
    const response = await fetch(base + route);
    const html = await response.text();
    assert.equal(response.status, 200, route);
    assert(
      html.includes("<h1") && html.includes('rel="canonical"'),
      `Initial content missing on ${route}`,
    );
  }
  const redirects = JSON.parse(fs.readFileSync("dist/redirects.json", "utf8"));
  for (const [from, to] of Object.entries(redirects)) {
    const response = await fetch(base + from, { redirect: "manual" });
    assert.equal(response.status, 301, `Wrong redirect status: ${from}`);
    assert.equal(
      response.headers.get("location"),
      to,
      `Wrong redirect target: ${from}`,
    );
  }
  const queryRedirect = await fetch(base + "/hashburger?source=legacy", {
    redirect: "manual",
  });
  assert.equal(queryRedirect.status, 301);
  assert.equal(
    queryRedirect.headers.get("location"),
    "/hash-burger?source=legacy",
  );
  const slashRedirect = await fetch(base + "/blue-lobster/", {
    redirect: "manual",
  });
  assert.equal(slashRedirect.status, 301);
  assert.equal(slashRedirect.headers.get("location"), "/blue-lobster");
  for (const route of [
    "/unknown-strain",
    "/releases/unknown-release",
    "/missing.js",
    "/404",
    "/404.html",
  ])
    assert.equal(
      (await fetch(base + route)).status,
      404,
      `Wrong missing-page status: ${route}`,
    );
  for (const route of [
    "/sitemap.xml",
    "/robots.txt",
    "/llms.txt",
    "/manus-routes.json",
    "/redirects.json",
    "/api/health",
  ])
    assert.equal((await fetch(base + route)).status, 200, route);
  const configResponse = await fetch(base + "/api/maps-config");
  assert.equal(configResponse.headers.get("cache-control"), "no-store");
  const configText = await configResponse.text();
  if (process.env.MANUS_API_BROWSER_KEY && process.env.MANUS_API_URL) {
    assert.equal(configResponse.status, 200);
    const config = JSON.parse(configText);
    assert.deepEqual(Object.keys(config), ["sdkUrl"]);
    assert.equal(
      new URL(config.sdkUrl).searchParams.get("key"),
      process.env.MANUS_API_BROWSER_KEY,
    );
    if (process.env.MANUS_API_KEY)
      assert(
        !configText.includes(process.env.MANUS_API_KEY),
        "Private server key exposed",
      );
  } else {
    assert.equal(
      configResponse.status,
      503,
      "Missing map settings must fail safely",
    );
  }
  console.log(
    "Production server verified: static HTML, all legacy 301s, canonical slash normalization, real 404s, SEO documents and health endpoint.",
  );
} finally {
  child.kill("SIGTERM");
}
