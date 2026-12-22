// JLPT App — YouTube Japanese caption fetcher (Cloudflare Worker)
// Paste this whole file into a Cloudflare Worker and press Deploy.
// Usage: https://<your-worker>.workers.dev/?v=<YouTube video ID>
const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, OPTIONS',
  'Content-Type': 'application/json; charset=utf-8',
};
const out = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: CORS });

async function playerResponse(v) {
  const clients = [
    { clientName: 'ANDROID', clientVersion: '20.10.38', androidSdkVersion: 34,
      ua: 'com.google.android.youtube/20.10.38 (Linux; U; Android 14) gzip' },
    { clientName: 'IOS', clientVersion: '20.10.4', deviceModel: 'iPhone16,2',
      ua: 'com.google.ios.youtube/20.10.4 (iPhone16,2; U; CPU iOS 18_3 like Mac OS X)' },
    { clientName: 'WEB', clientVersion: '2.20250312.04.00',
      ua: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0 Safari/537.36' },
  ];
  for (const c of clients) {
    try {
      const { ua, ...client } = c;
      const r = await fetch('https://www.youtube.com/youtubei/v1/player?prettyPrint=false', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'User-Agent': ua },
        body: JSON.stringify({ context: { client: { ...client, hl: 'ja', gl: 'JP' } }, videoId: v }),
      });
      const j = await r.json();
      const t = j?.captions?.playerCaptionsTracklistRenderer?.captionTracks;
      if (t && t.length) return { tracks: t, title: j?.videoDetails?.title || '' };
    } catch (e) {}
  }
  // Fallback: read the watch page
  try {
    const r = await fetch('https://www.youtube.com/watch?v=' + v + '&hl=ja', {
      headers: { 'User-Agent': clients[2].ua, 'Accept-Language': 'ja' },
    });
    const h = await r.text();
    const m = h.match(/"captionTracks":(\[.*?\])/);
    const tm = h.match(/<title>(.*?)<\/title>/);
    if (m) return { tracks: JSON.parse(m[1]), title: tm ? tm[1].replace(/ - YouTube$/, '') : '' };
  } catch (e) {}
  return null;
}

function decode(s) {
  return s.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&#(\d+);/g, (_, n) => String.fromCharCode(+n));
}

async function lines(url) {
  // json3 first
  try {
    const r = await fetch(url.replace(/&fmt=[^&]*/, '') + '&fmt=json3');
    const j = await r.json();
    const L = (j.events || []).filter(e => e.segs).map(e => ({
      t: (e.tStartMs || 0) / 1000,
      x: e.segs.map(s => s.utf8 || '').join('').replace(/\n/g, ' ').trim(),
    })).filter(l => l.x);
    if (L.length) return L;
  } catch (e) {}
  // XML fallback
  const r = await fetch(url);
  const x = await r.text();
  const L = [];
  for (const m of x.matchAll(/<(?:text|p) (?:start|t)="([\d.]+)"[^>]*>([\s\S]*?)<\/(?:text|p)>/g)) {
    const t = m[0].startsWith('<p') ? +m[1] / 1000 : +m[1];
    const s = decode(m[2].replace(/<[^>]+>/g, '')).replace(/\n/g, ' ').trim();
    if (s) L.push({ t, x: s });
  }
  return L;
}

export default {
  async fetch(req) {
    if (req.method === 'OPTIONS') return new Response(null, { headers: CORS });
    const u = new URL(req.url);
    const v = (u.searchParams.get('v') || '').trim();
    if (!/^[\w-]{11}$/.test(v)) return out({ ok: true, msg: 'JLPT caption worker is running. Add ?v=VIDEO_ID' });
    const p = await playerResponse(v);
    if (!p) return out({ error: 'no_captions' }, 404);
    const ja = p.tracks.filter(t => (t.languageCode || '').startsWith('ja'));
    const pick = ja.find(t => t.kind !== 'asr') || ja[0];
    if (!pick) return out({ error: 'no_japanese', langs: p.tracks.map(t => t.languageCode) }, 404);
    try {
      const L = await lines(pick.baseUrl);
      if (!L.length) return out({ error: 'empty' }, 502);
      return out({ v, title: p.title, auto: pick.kind === 'asr', lines: L });
    } catch (e) {
      return out({ error: 'fetch_failed' }, 502);
    }
  },
};
