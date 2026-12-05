const https = require('https');
const fs = require('fs');

https.get('https://lihaolong8517.github.io/beilin/', {
  headers: { 'User-Agent': 'Mozilla/5.0', 'Cache-Control': 'no-cache' },
}, (r) => {
  let b = '';
  r.on('data', (d) => { b += d; });
  r.on('end', () => {
    const loc = fs.readFileSync('index.html', 'utf8');
    const m = b.match(/<script id="stele-data" type="application\/json">([\s\S]*?)<\/script>/);
    console.log('status', r.statusCode, 'bytes', Buffer.byteLength(b), 'identical', b === loc);
    console.log('试读条目', m ? JSON.parse(m[1]).length : 'n/a');
    ['立即购买全本', 'wzyp.cn/item/rz5ro2', 'buy-qr.png', '已有访问码', 'unlock-panel']
      .forEach((k) => console.log((b.includes(k) ? 'OK  ' : 'MISS'), k));
  });
}).on('error', (e) => console.log('ERR', e.message));
