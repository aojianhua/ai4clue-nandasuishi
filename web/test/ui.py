import os,sys,tempfile,threading,secrets,logging
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server
sys.path.insert(0,'web')
tmp=tempfile.TemporaryDirectory()
secret=secrets.token_hex(24)
url='http://127.0.0.1:18794'
os.environ.update(ARCHIVE_DB=tmp.name,REVIEW_SECRET=secret,ARCHIVE_ORIGIN=url)
from app import app
logging.getLogger('werkzeug').setLevel(logging.ERROR)
server=make_server('127.0.0.1',18794,app,threaded=True)
threading.Thread(target=server.serve_forever,daemon=True).start()
from playwright.sync_api import sync_playwright
from pathlib import Path
import secrets
with sync_playwright() as api:
 b=api.chromium.launch(channel='chrome');ctx=b.new_context(permissions=['clipboard-read','clipboard-write'])
 p=ctx.new_page();p.set_default_timeout(5000)
 p.on('pageerror',lambda err:print('Error',err))
 p.goto(url)
 p.locator('.casehead [data-act=prompt]').click()
 assert '/agent.md' in p.evaluate('navigator.clipboard.readText()')
 p.locator('[data-tool=list]').click();p.locator('#find').fill('NJ-001');assert p.locator('.record').count()==1
 p.locator('.record').first.click();p.locator('#detail [data-act=submit]').first.click()
 q=p.locator('#postForm');q.locator('input[name=name]').fill('实测账号')
 code='验证表单'+secrets.token_hex(4)
 q.locator('[name=title]').fill(code)
 q.locator('[name=text]').fill('这里是本机浏览器的测试样本，不会上传至正式公开网站或写入生产环境的任何数据。'+code)
 q.locator('[name=method]').select_option('AI 辅助');q.locator('[name=model]').fill('测试模型')
 q.locator('[name=label]').fill('示例');q.locator('[name=url]').fill('https://example.org/test')
 q.locator('[type=file]').set_input_files('web/assets/notice.jpg')
 q.locator('[name=consent]').check();q.locator('[type=submit]').first.click()
 p.wait_for_selector('#modal [data-act=mine]');p.locator('#modal [data-act=mine]').click();p.get_by_text(code,exact=True).wait_for()
 print('Local browser: prompt copied, search, upload, private receipt passed')
 p.goto(url+'/admin');p.locator('[name=token]').fill(secret);p.locator('#adm [type=submit]').first.click()
 q=p.locator('article').filter(has_text=code)
 q.locator('select[name=action]').select_option('merge');q.locator('[name=note]').fill('仅做本机审核测试')
 q.locator('[type=checkbox]').check();p.on('dialog',lambda d:d.accept());q.locator('[type=submit]').first.click()
 p.get_by_text('审核记录已保存').wait_for();p.goto(url+'/c/NJ-001')
 p.locator('#detail').get_by_text(code,exact=True).first.wait_for()
 print('Local browser: merge with attribution and detail page passed')
 b.close()


server.shutdown()
