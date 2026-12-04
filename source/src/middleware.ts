import { defineMiddleware } from "astro:middleware";
import { publicMapsConfig } from "../map-config.mjs";

export const onRequest = defineMiddleware((context, next) => {
  if (context.url.pathname !== "/api/maps-config") return next();
  const config = publicMapsConfig();
  return new Response(JSON.stringify(config || { error: "Map unavailable" }), {
    status: config ? 200 : 503,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
    },
  });
});
