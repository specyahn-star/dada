import { canonicalRoutes } from '../data/catalog';
export function GET() {
  const entries = canonicalRoutes.map(route => `<url><loc>https://dadaexotics.com${route.path}</loc></url>`).join('');
  return new Response(`<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${entries}</urlset>`, { headers: { 'Content-Type': 'application/xml' } });
}
