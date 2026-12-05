const https = require('https');
const fs = require('fs');

https.get('https://lihaolong8517.github.io/beilin/', {
  headers: { 'User-Agent': 'Mozilla/5.0', 'Cache-Control': 'no-cache', Pragma: 'no-cache' },
}, (r) => {
  const chunks = [];
  r.on('data', (d) => chunks.push(d));
  r.on('end', () => {
    const live = Buffer.concat(chunks).toString('utf8');
    const loc = fs.readFileSync('index.html', 'utf8');
    console.log('live', Buffer.byteLength(live), 'local', Buffer.byteLength(loc), 'identical', live === loc);
    if (live !== loc) {
      let i = 0;
      while (i < live.length && i < loc.length && live[i] === loc[i]) i++;
      console.log('first diff at', i);
      console.log('live :', JSON.stringify(live.slice(Math.max(0, i - 70), i + 70)));
      console.log('local:', JSON.stringify(loc.slice(Math.max(0, i - 70), i + 70)));
    }
  });
}).on('error', (e) => console.log('ERR', e.message));
