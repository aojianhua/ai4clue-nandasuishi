from pathlib import Path
Path('test-output').mkdir(exist_ok=True)
import sys,os,tempfile,threading,logging,json
from pathlib import Path
sys.path.insert(0,'web')
from werkzeug.serving import make_server
from playwright.sync_api import sync_playwright
tmp=tempfile.TemporaryDirectory()
secret=os.urandom(32).hex()
url='http://127.0.0.1:18793'
os.environ.update(ARCHIVE_DB=tmp.name,REVIEW_SECRET=secret,ARCHIVE_ORIGIN=url)
from app import app
logging.getLogger('werkzeug').setLevel(logging.ERROR)
server=make_server('127.0.0.1',18793,app,threaded=True)
threading.Thread(target=server.serve_forever,daemon=True).start()
c=app.test_client()
def call(path,data=None,key='',status=200):
 r=c.open('/api/v1/'+path,method='POST' if data else 'GET',json=data,headers={'Authorization':'Bearer '+key})
 assert r.status_code==status,(path,r.status_code,r.data[:120])
 return r.json
def queue():return call('pending')['items']
u=call('contributors',dict(name='测试甲方'),status=201)['token']
other=call('contributors',dict(name='测试乙方'),status=201)['token']
j=dict(title='仅供测试的标题',text='保密正文，未经确认前不可见。这里的文字只供测试隐藏或公开部分信息。',parent='NJ-001',relation='质疑',focus='保密焦点',category='档案',method='人工',consent=True,sources=[dict(label='私有来源',url='https://example.org/private')])
preview=dict(preview='这个摘要只有临时数据库能看到，投稿人同意在审核期间展示。',preview_consent=True)
call('submissions',dict(j,**preview,method='Agent',model='https://example.org/'),u,400)
pid=call('submissions',j,u,201)['id']
assert not queue() and call('stats')['pending']==0
path='me/'+pid+'/preview'
call(path,preview,other,404)
call(path,dict(preview,preview='不应该允许提交这样的联系信息 13800000000'),u,400)
call(path,preview,u)
assert len(queue())==1 and call('stats')['pending']==1
assert not any(x in json.dumps(queue(),ensure_ascii=False) for x in ['保密','私有来源','example.org','image','targets'])
call('clues/'+pid,status=404)
call(path,{'preview_consent':False},u)
assert not queue()
call(path,preview,u)
call('pending/'+pid+'/report',{'report':True})
assert call('admin',key=secret)['items'][0]['flagged']
call('admin/'+pid,dict(action='moderate',note='下架测试'),secret)
assert not queue()
call(path,preview,u,409)
call('admin/'+pid,dict(action='reject',note='退回测试'),secret)
call('pending/'+pid,status=404)
print('PASS private, explicit consent, revoked, report, moderation, rejection, isolation',flush=True)
with sync_playwright() as api:
 b=api.chromium.launch(channel='chrome')
 p=b.new_page();v=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
 errors=[]
 for z in [p,v]:
  z.set_default_timeout(5500)
  z.on('pageerror',lambda e:(print(e),errors.append(e)))
 p.goto(url)
 p.locator('header [data-act=submit]').click()
 f=p.locator('#postForm')
 f.locator('[name=name]').fill('本地体验')
 for name in ('title','text'):f.locator('[name='+name+']').fill(j[name]+'乙')
 f.locator('[name=label]').fill('临时材料')
 f.locator('[name=url]').fill('https://example.org/private')
 f.locator('[name=consent]').check();f.locator('[name=previewConsent]').check()
 f.locator('[name=preview]').fill(preview['preview'])
 f.locator('[type=submit]').click()
 p.wait_for_selector('#modal [data-act=mine]')
 pid=queue()[0]['id']
 v.goto(url+'/#pending')
 v.locator('.waiting').wait_for()
 assert '保密' not in v.locator('body').inner_text()
 assert v.evaluate('innerWidth===document.body.scrollWidth')
 out=Path('test-output');out.mkdir(parents=True,exist_ok=True)
 v.screenshot(path=str(out/'pending-sample.png'))
 v.locator('.waiting h2 a').tap()
 v.wait_for_selector('.waiting')
 assert v.url.endswith('/pending/'+pid)
 v.locator('[data-act=reportPreview]').wait_for()
 call('admin/'+pid,dict(action='publish',note='本地审核通过'),secret)
 assert not queue() and call('pending/'+pid)['state']=='published'
 v.reload()
 v.wait_for_selector('#detail[open]')
 assert v.url.endswith('/c/'+pid)
 assert not errors
 print('PASS browser opt-in, mobile preview, permanent link after approval')
 b.close()
server.shutdown()
