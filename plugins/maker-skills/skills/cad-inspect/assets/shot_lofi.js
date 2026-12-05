const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport:{width:1150,height:900}});
  const errs=[]; p.on('pageerror', e=>errs.push(e.message));
  await p.route('**fonts.googleapis.com/**', r => r.abort());
  await p.goto('file://' + process.argv[2]); await p.waitForTimeout(500);
  const v = p.locator('.view'); 
  await v.nth(0).screenshot({path: 'v2_end.png'});
  await v.nth(1).screenshot({path: 'v2_seat.png'});
  await v.nth(2).screenshot({path: 'v2_front.png'});
  // await v.nth(3).screenshot({path: 'v2_top.png'});
  console.log('errors', JSON.stringify(errs)); await b.close();
})();
