const { dayNo } = require('./plan.js'), { row, fixed } = require('./robust4.js'), { basket } = require('./combo10.js'), { e, FINE } = require('./world3.js');
Object.assign(fixed, { za: () => 'za1', za5: () => 'za5', kr10: () => 'kr10', tw10: () => 'tw10', th1: () => 'th1', th10: () => 'th10' });
const mk = (l, n, by = {}) => { const nb = {}; for (const k of l) for (const y of [2015, 2018, 2022]) { const s = fixed[k](y); if (s) nb[s] = by[k] || n; } return { more: y => l.map(k => fixed[k](y)).filter(Boolean), needBy: nb }; };
module.exports = { mk };
if (require.main === module) { const N = 60; row('plan', {}, N);
  for (const n of [1.5, 2, 3, 4]) row(`+ South Africa from ${n}x`, mk(['za'], n), N); row('+ South Africa ($5M) from 1.5x', mk(['za5'], 1.5), N);
  for (const k of ['hk', 'sr', 'il']) row(`+ ${k} from 4x`, mk([k], 4), N);
  row('liquidity: kr tw th at $10M', mk(['kr10', 'tw10', 'th10'], 4), N); row('liquidity: kr tw $5M th $3M', mk(['kr', 'tw', 'th'], 4), N);
  row('kr tw th jp eu za from 4x', mk(['kr', 'tw', 'th', 'jp', 'eu', 'za'], 4), N); row('kr tw th jp eu from 4x, za from 1.5x', mk(['kr', 'tw', 'th', 'jp', 'eu', 'za'], 4, { za: 1.5 }), N); row('kr tw th za from 4x', mk(['kr', 'tw', 'th', 'za'], 4), N); row('kr tw th from 4x, za from 1.5x', mk(['kr', 'tw', 'th', 'za'], 4, { za: 1.5 }), N);
  row('ALL 12 tested markets from 4x', mk(['kr', 'tw', 'th', 'id', 'jp', 'eu', 'ca', 'au', 'hk', 'il', 'sr', 'za'], 4), N); row('ALL 12 tested markets from 5x', mk(['kr', 'tw', 'th', 'id', 'jp', 'eu', 'ca', 'au', 'hk', 'il', 'sr', 'za'], 5), N); }
