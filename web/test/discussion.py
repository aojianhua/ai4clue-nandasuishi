from pathlib import Path
Path('test-output').mkdir(exist_ok=True)
import os,sys,tempfile,threading,secrets,logging
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server
sys.path.insert(0,'web')
tmp=tempfile.TemporaryDirectory()
secret=secrets.token_hex(24)
url='http://127.0.0.1:18792'
os.environ.update(ARCHIVE_DB=tmp.name,REVIEW_SECRET=secret,ARCHIVE_ORIGIN=url)
from app import app
logging.getLogger('werkzeug').setLevel(logging.ERROR)
server=make_server('127.0.0.1',18792,app,threaded=True)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as engine:
 b=engine.chromium.launch(channel='chrome')
 ctx=b.new_context(permissions=['clipboard-read','clipboard-write'])
 q=ctx.new_page();m=b.new_page();vis=b.new_page()
 errors=[]
 for p in [q,m,vis]:
  p.on('pageerror',lambda err:(errors.append(err),print('ERROR',err,flush=True)))
  p.set_default_timeout(5300)
 m.on('dialog',lambda d:d.accept())
 def shot(p,n):
  p.wait_for_timeout(400)
  p.screenshot(path='test-output/'+n+'.png')
 vis.goto(url);vis.wait_for_selector('.orb')
 q.goto(url+'/c/NJ-001');q.wait_for_selector('#detail[open]')
 q.locator('#detail [data-act=counter]').click()
 assert '反方' in q.evaluate('navigator.clipboard.readText()')
 def post(title,kind,first=False):
  q.locator('#detail [data-act=challenge]').click()
  f=q.locator('#postForm')
  f.wait_for()
  if first:f.locator('[name=name]').fill('测试编辑')
  assert f.locator('[name=relation]:checked').input_value()=='质疑'
  f.get_by_text(kind,exact=True).first.click()
  f.locator('[name=focus]').fill('测试争议点，仅用于临时数据库')
  if first:
   f.locator('[data-act=addTarget]').click()
   f.locator('[name=extraId]').select_option('NJ-002')
   f.locator('[name=extraKind]').select_option('补充')
  f.locator('[name=title]').fill(title)
  f.locator('[name=text]').fill('这里是本地临时库中的讨论演示材料，专用于验证审核工作流，禁止公开。'+title)
  f.locator('#useOriginal').click()
  f.locator('.sourcePick').first.click()
  f.locator('[name=consent]').check()
  f.locator('[type=submit]').click()
  q.wait_for_selector('#modal [data-act=mine]')
  assert not vis.get_by_text(title,exact=True).count()
  m.goto(url+'/admin')
  m.locator('#adm input').fill(secret);m.locator('#adm button').click()
  row=m.locator('article').filter(has_text=title).first
  target=row.locator('[name=relation]')
  assert target.input_value()==kind
  row.locator('[name=action]').select_option('merge')
  row.locator('[name=note]').fill('模拟审核说明，不会上传')
  row.locator('[type=checkbox]').check();pid=row.locator('[data-review]').get_attribute('data-review')
  row.locator('[type=submit]').click()
  m.get_by_text('审核记录已保存').wait_for()
  return pid
 pid=post('本地模拟质疑','质疑',True)
 vis.bring_to_front();vis.wait_for_selector('.branchCount',timeout=24000)
 assert vis.locator('.branchCount').count()==2
 print('PASS moderated submission and live update with two linked originals',flush=True)
 q.goto(url+'/c/'+pid)
 second=post('回应测试材料','修正')
 m.locator('details > summary').filter(has_text='本地模拟质疑').first.click()
 section=m.locator('.moderation').first
 section.locator('[name=reply]').select_option(second);section.locator('[name=note]').fill('公开的回应已收录')
 section.locator('[type=submit]').click()
 m.wait_for_function("document.querySelector('.moderation')?.innerText.includes('已回应')")
 vis.goto(url);vis.locator('.branchCount[data-val=NJ-001]').click()
 vis.locator('#family [data-act=expand]').click()
 assert vis.locator('#family').get_by_text('回应测试材料',exact=True).count()==1
 shot(vis,'thread-check')
 vis.locator('#family').get_by_text('本地模拟质疑',exact=True).first.click()
 vis.locator('#detail').get_by_text('本条异议已回应',exact=True).first.wait_for()
 shot(vis,'reply-check')
 vis.set_viewport_size({'width':390,'height':844})
 shot(vis,'reply-small')
 vis.locator('#detail [data-act=challenge]').click();shot(vis,'compose-small')
 assert not errors
 print('PASS challenge of challenge, response resolution, revision history, tree, counter prompt')
 b.close()
server.shutdown()
