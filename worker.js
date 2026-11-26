// cv.edgarvelasco.workers.dev — static assets + profile view counter (D1).
// GET  /api/views -> { views }            current total
// POST /api/views -> { views, counted }   counts one unique visitor per day
// Uniqueness key = SHA-256(day | ip | user-agent | salt); raw IPs are never stored.

const JSON_HEADERS = { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' };
const BOT = /bot|crawl|spider|slurp|preview|facebookexternalhit|linkedinbot|whatsapp|telegram|curl|wget|python|headless/i;

const json = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: JSON_HEADERS });

async function sha256(text) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('');
}

async function total(db) {
  const row = await db.prepare('SELECT n FROM counter WHERE id = 1').first();
  return row ? row.n : 0;
}

async function countVisit(request, env, ctx) {
  const ua = request.headers.get('user-agent') || '';
  if (BOT.test(ua)) return json({ views: await total(env.DB), counted: false });

  const day = new Date().toISOString().slice(0, 10);
  const ip = request.headers.get('cf-connecting-ip') || '';
  const key = await sha256(`${day}|${ip}|${ua}|cv-edgarvelasco`);

  const ins = await env.DB.prepare('INSERT OR IGNORE INTO visits (key, day) VALUES (?, ?)').bind(key, day).run();
  let views;
  if (ins.meta.changes > 0) {
    const row = await env.DB.prepare('UPDATE counter SET n = n + 1 WHERE id = 1 RETURNING n').first();
    views = row.n;
    // Keep the dedupe table small: drop keys older than 2 days
    const cutoff = new Date(Date.now() - 2 * 86400e3).toISOString().slice(0, 10);
    ctx.waitUntil(env.DB.prepare('DELETE FROM visits WHERE day < ?').bind(cutoff).run());
  } else {
    views = await total(env.DB);
  }
  return json({ views, counted: ins.meta.changes > 0 });
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === '/api/views') {
      try {
        if (request.method === 'POST') return await countVisit(request, env, ctx);
        if (request.method === 'GET') return json({ views: await total(env.DB) });
        return json({ error: 'method not allowed' }, 405);
      } catch (e) {
        return json({ error: 'unavailable' }, 503);
      }
    }
    return env.ASSETS.fetch(request);
  }
};
