from pathlib import Path
Path('test-output').mkdir(exist_ok=True)
from playwright.sync_api import sync_playwright
import sys
root=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:18799"
with sync_playwright() as a:
 b=a.chromium.launch(channel='chrome');ctx=b.new_context(permissions=['clipboard-read','clipboard-write']);p=ctx.new_page()
 errors=[]
 p.on('pageerror',lambda e: (errors.append(e),print('Error',e)))
 p.on('response',lambda r:print(r.url,r.status) if r.status>=400 else None)
 p.set_default_timeout(12000)
 p.goto(root,wait_until='domcontentloaded',timeout=30000)
 p.wait_for_selector('.hub')
 assert not p.locator('header .brand, header img, .plane canvas, script[src*="orb.js"]').count()
 assert int(p.locator('.orb strong').inner_text())==int(p.locator('.metrics b').first.inner_text()) >= p.locator('.leaf').count()
 def shot(name):
  p.screenshot(path='test-output/'+name+'.png')
 for w,h in [(1440,900),(1366,768),(1024,768),(768,1024),(390,844),(320,700),(360,740)]:
  p.set_viewport_size(dict(width=w,height=h));p.wait_for_timeout(1550)
  assert p.evaluate("document.body.scrollWidth <= innerWidth && document.querySelector('nav').getBoundingClientRect().right <= document.querySelector('.actions').getBoundingClientRect().left")
  print(w,p.locator('.leaf').count(),p.evaluate('''()=>{let bounds=[...document.querySelectorAll('.leaf span,.hub span,.casehead .buttons,.canvasTools')].map(el=>[el.innerText,el.getBoundingClientRect()]);return bounds.flatMap(([name,a],i)=>[...(a.x<0||a.right>innerWidth||a.bottom>document.body.scrollHeight?[name]:[]),...bounds.slice(i+1).filter(([s,b])=>a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top).map(([s,b])=>name+'+'+s)])}'''),flush=True)
  shot('g'+str(w))
 p.locator('.hub[data-val=物证]').click();p.wait_for_timeout(1100);shot('focus')
 p.locator('.leaf[data-id=NJ-001]').click()
 p.wait_for_selector('#detail[open]');shot('evidence');p.keyboard.press('Escape')
 p.locator('.backBtn').click()
 p.locator('[data-tool=list]').click();p.locator('#find').fill('NJ-001');assert p.locator('.record').count()==1
 p.locator('.listinfo [data-act=reset]').click()
 p.locator('[data-tool=graph]').click()
 p.locator('[data-tool=plus]').click()
 print(p.locator('[data-tool=percent]').inner_text())
 p.locator('.casehead [data-act=prompt]').click()
 assert '/agent.md' in p.evaluate('navigator.clipboard.readText()')
 for n in ['时间线','线索地图','资料来源','协作中心','线索图谱']:
  p.locator('#nav').get_by_text(n,exact=True).first.click()
  print(n,p.evaluate('[document.body.scrollWidth,innerWidth]'))
 p.set_viewport_size(dict(width=1440,height=900));p.wait_for_timeout(1230)
 p.locator('.leaf[data-id=NJ-001] span').hover();p.wait_for_timeout(410);shot('hover')
 assert not errors
 b.close()
