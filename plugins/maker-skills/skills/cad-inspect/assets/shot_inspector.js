const { chromium } = require('playwright');
const SP = process.argv[2], PAGE = process.argv[3];
(async () => {
  const b = await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
  const p = await b.newPage({viewport:{width:1300,height:900}});
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type()==='error') errs.push(m.text()); });
  await p.route('**/three.min.js', r => r.fulfill({path: SP + '/three/package/build/three.min.js', contentType:'text/javascript'}));
  await p.route('**/OrbitControls.js', r => r.fulfill({path: SP + '/three/package/examples/js/controls/OrbitControls.js', contentType:'text/javascript'}));
  await p.goto('file://' + PAGE); await p.waitForTimeout(2500);
  for (const v of ["iso","front","left","top"]) {
    await p.click(`#views button[data-v="${v}"]`); await p.waitForTimeout(1200);
    await p.locator('.stage').screenshot({path: `${SP}/cedar_${v}.png`});
  }
  await p.click('#views button[data-v="iso"]'); await p.fill('#ex','0.8'); await p.dispatchEvent('#ex','input'); await p.waitForTimeout(1200);
  await p.locator('.stage').screenshot({path: `${SP}/cedar_explode.png`});
  console.log('errors:', JSON.stringify(errs));
  await b.close();
})();
