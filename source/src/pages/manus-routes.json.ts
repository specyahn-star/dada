import { allRoutes } from '../data/catalog';
export function GET() {
  return new Response(JSON.stringify({ routes: allRoutes }), { headers: { 'Content-Type': 'application/json' } });
}
