const fs = require('fs');
const reqs = JSON.parse(fs.readFileSync('reqs.json', 'utf8'));
(async () => {
  const out = {};
  for (const r of reqs) {
    const t0 = Date.now();
    try {
      const res = await fetch(r.url, { method: r.method || 'GET', headers: r.headers || {}, body: r.body || undefined, redirect: 'follow' });
      const buf = Buffer.from(await res.arrayBuffer());
      out[r.name] = { status: res.status, ms: Date.now() - t0, size: buf.length, body: r.binary ? buf.toString('base64') : buf.toString('utf8').slice(0, 4000), resHeaders: Object.fromEntries(res.headers.entries()) };
    } catch (e) {
      out[r.name] = { error: e.message, ms: Date.now() - t0 };
    }
    console.log(r.name, 'done');
  }
  fs.writeFileSync('out.json', JSON.stringify(out, null, 1));
  console.log('egress ip: ' + (await (await fetch('https://api.ipify.org')).text()));
})().catch(e => { console.error(e); process.exit(1); });
