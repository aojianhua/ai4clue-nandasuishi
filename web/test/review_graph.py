from pathlib import Path
Path('test-output').mkdir(exist_ok=True)
from playwright.sync_api import sync_playwright
import sys
root=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:18799'
with sync_playwright() as api:
 b=api.chromium.launch(channel='chrome')
 ctx=b.new_context(viewport={'width':1366,'height':768})
 p=ctx.new_page()
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_default_timeout(7500)
 p.goto(root,wait_until="domcontentloaded",timeout=30000)
 p.wait_for_selector('.leaf')
 items=p.locator('a.leaf').evaluate_all('els=>els.map(a=>a.dataset.id)')
 for id in items:
  p.locator('.leaf[data-id="'+id+'"] span').click()
  assert p.url.endswith('/c/'+id)
  assert id in p.locator('#detail .dialogTop').inner_text()
  p.keyboard.press('Escape')
  p.wait_for_selector('#detail[open]',state='detached')
 print(len(items),'clicks verified',flush=True)
 p.locator('[data-tool=filter]').click()
 p.locator('#status').select_option('待核实')
 p.wait_for_selector('.leaf.unknown')
 assert p.locator('.leaf:not(.unknown)').count()==0
 p.locator('.backBtn').click()
 p.locator('.orb').wait_for()
 p.mouse.move(572,356);p.mouse.down();p.mouse.move(600,355,steps=3);p.mouse.up()
 assert p.locator('.plane').evaluate("x=>x.style.transform.includes('28px')")
 p.locator('[data-tool=fit]').click()
 assert p.locator('.plane').evaluate("x=>!x.style.transform.includes('28px')")
 p.mouse.move(700,455);p.mouse.wheel(0,-100);p.wait_for_timeout(200)
 print('zoom',p.locator('[data-tool=percent]').inner_text(),flush=True)
 p.locator('[data-tool=fit]').click()
 for n in ['时间线','线索地图','资料来源','协作中心']:
  p.locator('#nav').get_by_text(n,exact=True).click()
  p.wait_for_selector('.page')
  p.screenshot(path='test-output/review_'+n+'.png')
 m=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1)
 m.goto(root,timeout=30000);m.wait_for_selector('.hub')
 for v in ['时间','目击','地点','物证','档案','推演']:
  m.locator('.hub[data-val="'+v+'"]').tap()
  m.locator('.leaf span').first.tap()
  m.wait_for_selector('#detail[open]')
  m.locator('#detail .close').tap()
  m.locator('.backBtn').tap()
 print('six touch branches OK',errors,flush=True)
 assert not errors
 if root.startswith('https'):
  for img in ['01.webp','02.webp','03.webp','01.png','02.png','03.png']:
   assert ctx.request.get(root+'/assets/'+img).status==404
  print('Old images not served')
 b.close()
