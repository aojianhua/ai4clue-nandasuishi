from pathlib import Path
Path('test-output').mkdir(exist_ok=True)
from playwright.sync_api import sync_playwright
import sys
url=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:18799'
with sync_playwright() as api:
 b=api.chromium.launch(channel='chrome')
 p=b.new_page(viewport={'width':1440,'height':990})
 p.on('pageerror',lambda err: print('ERROR',err))
 p.on('response',lambda r:print('BAD',r.status,r.url) if r.status>=400 else None)
 p.goto(url,wait_until='load',timeout=25000)
 print(p.locator('body').inner_text()[:124]);p.wait_for_selector('.leaf',timeout=7000)
 for w,h in [(1440,990),(390,860)]:
  p.set_viewport_size({'width':w,'height':h});p.wait_for_load_state('networkidle',timeout=18000);p.wait_for_timeout(100)
  p.screenshot(path=f'test-output/home{w}.png')
 for n in ['时间线','线索地图','资料来源','协作中心','线索图谱']:
  p.locator('#nav').get_by_text(n,exact=True).click()
  print(n,p.evaluate('[document.body.scrollWidth,innerWidth]'))
  if n=='线索地图':p.screenshot(path='test-output/places.png')
 p.locator('.leaf').first.click()
 p.screenshot(path='test-output/dialog.png')
 b.close()
