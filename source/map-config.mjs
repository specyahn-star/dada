/**
 * Read at runtime, not during the static build. Only the platform browser key
 * is intended for browser output; MANUS_API_KEY must never be used here.
 * @param {Record<string, string | undefined>} env
 */
export function publicMapsConfig(env = process.env) {
  const base = env.MANUS_API_URL;
  const browserKey = env.MANUS_API_BROWSER_KEY;
  if (!base || !browserKey) return null;
  try {
    const sdk = new URL(`${base.replace(/\/$/, "")}/v1/maps/proxy/maps/api/js`);
    if (sdk.protocol !== "https:") return null;
    sdk.searchParams.set("key", browserKey);
    sdk.searchParams.set("v", "weekly");
    sdk.searchParams.set("loading", "async");
    sdk.searchParams.set("callback", "__dadaMapReady");
    return { sdkUrl: sdk.href };
  } catch {
    return null;
  }
}
