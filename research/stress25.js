const { many, end, plan, f } = require('./base.js'); const { live } = require('./live25.js'); const four = /^(KRX|TWSE|SET|JSE):/; const go = (n, o, N = 60) => console.log(n.padEnd(52), f(many(o, 2018, end, N)));
go('live', live()); go('1% a trade in the four new countries', live({ costBy: (s, x) => four.test(s) ? 1 : x })); go('double costs on every stock', live({ cost: .6 }));
module.exports = { go };
