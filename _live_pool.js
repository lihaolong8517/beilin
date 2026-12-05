/** 线上实测：抓线上 index.html + keys.json，真的用卡密解一次。 */
const https = require('https');
const crypto = require('crypto');
const B = 'https://lihaolong8517.github.io/beilin/';

const b64d = (s) => Buffer.from(s, 'base64');
const sha256 = (s) => crypto.createHash('sha256').update(s, 'utf8').digest();
const tagOf = (c) => sha256(c).subarray(0, 6).toString('base64').replace(/\+/g, '-').replace(/\//g, '_');
const get = (u) => new Promise((r) => https.get(u + '?t=' + Date.now(), (res) => {
  let s = '';
  res.on('data', (d) => { s += d; });
  res.on('end', () => r(s));
}).on('error', () => r(null)));

const CODES = [
  ['卡密0001', 'X2GE4P6XQVNE'],
  ['卡密2500', 'VW5HRM36DVKE'],
  ['测试买家', '94WBRMNR'],
];

(async () => {
  const html = await get(B + 'index.html');
  const keys = await get(B + 'keys.json');
  if (!html || !keys) { console.log('抓取失败'); process.exit(1); }
  const lock = JSON.parse(html.match(/<script id="stele-lock"[^>]*>([\s\S]*?)<\/script>/)[1]);
  const pool = JSON.parse(keys);
  const byTag = new Map(pool.map((e) => [e[0], e]));
  console.log(`线上：iter=${lock.iter} 池=${pool.length} 条`);

  let bad = 0;
  for (const [name, code] of CODES) {
    const rec = byTag.get(tagOf(code));
    if (!rec) { console.log(`× ${name} ${code} 卡池里没有`); bad++; continue; }
    try {
      const kek = crypto.pbkdf2Sync(code, b64d(lock.salt), lock.iter, 32, 'sha256');
      const d = crypto.createDecipheriv('aes-256-gcm', kek, Buffer.alloc(12));
      d.setAuthTag(b64d(rec[1]).subarray(-16));
      const dek = Buffer.concat([d.update(b64d(rec[1]).subarray(0, -16)), d.final()]);
      const dd = crypto.createDecipheriv('aes-256-gcm', dek, b64d(lock.iv));
      dd.setAuthTag(b64d(lock.data).subarray(-16));
      const list = JSON.parse(Buffer.concat([dd.update(b64d(lock.data).subarray(0, -16)), dd.final()]).toString('utf8'));
      console.log(`√ ${(name + ' ' + code).padEnd(22)} 线上解开 ${list.length} 通`);
    } catch (e) {
      console.log(`× ${(name + ' ' + code).padEnd(22)} ${e.message}`);
      bad++;
    }
  }
  process.exit(bad ? 1 : 0);
})();
