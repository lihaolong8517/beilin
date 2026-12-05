/** 线上体检：脚本语法、卡池、试读条数、解锁器关键片段 */
const https = require('https');
const vm = require('vm');

const U = 'https://lihaolong8517.github.io/beilin/';

function get(url) {
  return new Promise((res, rej) => {
    https.get(url, { headers: { 'User-Agent': 'Mozilla/5.0', 'Cache-Control': 'no-cache' } }, (r) => {
      let b = '';
      r.on('data', (d) => { b += d; });
      r.on('end', () => res({ status: r.statusCode, body: b }));
    }).on('error', rej);
  });
}

(async () => {
  const home = await get(U);
  const html = home.body;
  console.log('首页', home.status, Buffer.byteLength(html), 'B');

  const blocks = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
  let bad = 0;
  blocks.forEach((code, i) => {
    try { new vm.Script(code, { filename: 'live-' + i }); } catch (e) { bad++; console.log('✘ 脚本', i + 1, '语法错误：', e.message); }
  });
  console.log('内联脚本 ' + blocks.length + ' 段，语法错误 ' + bad + ' 处');

  console.log('tagOf 转义正确:', html.includes("replace(/\\+/g, '-')"));
  console.log('试读条数:', JSON.parse(html.match(/<script id="stele-data" type="application\/json">([\s\S]*?)<\/script>/)[1]).length);

  const keys = await get(U + 'keys.json');
  console.log('keys.json', keys.status, JSON.parse(keys.body).length, '条');
})();
