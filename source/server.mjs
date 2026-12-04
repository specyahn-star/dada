import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { publicMapsConfig } from "./map-config.mjs";

const root = path.resolve("dist");
const port = Number(process.env.PORT ?? 3000);
const mimeTypes = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".json": "application/json",
  ".xml": "application/xml; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".woff2": "font/woff2",
  ".ico": "image/x-icon",
};
const routes = new Set(
  JSON.parse(
    fs.readFileSync(path.join(root, "manus-routes.json"), "utf8"),
  ).routes.map((route) => route.path),
);
const redirects = JSON.parse(
  fs.readFileSync(path.join(root, "redirects.json"), "utf8"),
);

function serve(response, file, status = 200, method = "GET") {
  response.writeHead(status, {
    "Content-Type": mimeTypes[path.extname(file)] || "application/octet-stream",
    "Cache-Control": file.endsWith(".html") ? "public,max-age=0" : "no-cache",
    "X-Content-Type-Options": "nosniff",
  });
  if (method === "HEAD") return response.end();
  fs.createReadStream(file).pipe(response);
}

export const server = http.createServer((request, response) => {
  if (!["GET", "HEAD"].includes(request.method || "")) {
    response.writeHead(405, { Allow: "GET, HEAD" });
    return response.end();
  }
  let pathname;
  let query;
  try {
    const requestUrl = new URL(request.url || "/", "http://localhost");
    pathname = decodeURIComponent(requestUrl.pathname);
    query = requestUrl.search;
  } catch {
    response.writeHead(400);
    return response.end("Invalid URL");
  }
  if (pathname === "/api/health") {
    response.writeHead(200, { "Content-Type": "application/json" });
    return response.end('{"ok":true}');
  }
  if (pathname === "/api/maps-config") {
    const config = publicMapsConfig();
    response.writeHead(config ? 200 : 503, {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
    });
    return response.end(
      request.method === "HEAD"
        ? undefined
        : JSON.stringify(config || { error: "Map unavailable" }),
    );
  }

  const normalized =
    pathname !== "/" && pathname.endsWith("/")
      ? pathname.slice(0, -1)
      : pathname;
  if (redirects[normalized]) {
    response.writeHead(301, { Location: redirects[normalized] + query });
    return response.end();
  }
  if (pathname !== "/" && pathname.endsWith("/") && routes.has(normalized)) {
    response.writeHead(301, { Location: normalized + query });
    return response.end();
  }

  const direct = path.resolve(root, `.${pathname}`);
  if (!direct.startsWith(root + path.sep) && direct !== root) {
    response.writeHead(400);
    return response.end();
  }
  if (routes.has(pathname)) {
    const file =
      pathname === "/"
        ? path.join(root, "index.html")
        : path.join(direct, "index.html");
    return serve(response, file, 200, request.method);
  }
  if (fs.existsSync(direct) && fs.statSync(direct).isFile())
    return serve(
      response,
      direct,
      pathname === "/404.html" ? 404 : 200,
      request.method,
    );
  return serve(response, path.join(root, "404.html"), 404, request.method);
});

server.listen(port, "0.0.0.0", () =>
  console.log(`Dada static HTML server ready on port ${server.address().port}`),
);
