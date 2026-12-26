import os,sys,tempfile,pathlib,io
from PIL import Image
sys.path.insert(0,'web')
t=tempfile.TemporaryDirectory()
os.environ.update(ARCHIVE_DB=t.name,REVIEW_SECRET='Z'*46)
from app import app
c=app.test_client()
def call(method,path,data=None,key='',code=200):
 kw={'headers':{'Authorization':'Bearer '+key}}
 if data and 'images' in data:kw['data']=data
 elif data:kw['json']=data
 r=c.open('/api/v1'+path,method=method,**kw)
 assert r.status_code==code,(path,r.status_code,r.data[:160])
 return r.json if r.is_json else r.data
import json
cl=call('GET','/clues?full=1')
assert cl['total']==38
assert all(x['sources'] and x['body'] for x in cl['items'])
assert len({s['url'] for x in cl['items'] for s in x['sources']})==123
A='Z'*46
u=call('POST','/contributors',dict(name='模拟存档'),code=201)['token']
other=call('POST','/contributors',dict(name='模拟存档'),code=201)['token']
def img():
 im=Image.new('RGB',(160,40),'red')
 ex=im.getexif();ex[270]='remove_me'
 b=io.BytesIO();im.save(b,format='JPEG',exif=ex);b.seek(0);return b,'scan.jpg'
j=dict(title='测试修订稿件',text='这是一份用于核验审核及公开补充全流程的测试材料，仅保留在本机独立测试库。',category='档案',model='Example',method='Agent',consent=True,sources=[{'label':'测试材料','url':'https://example.org/'}],parent='NJ-001')
call('POST','/submissions',j,code=401)
call('POST','/submissions',dict(j,consent=False),u,400)
call('POST','/submissions',dict(j,sources=[dict(label='恶意',url='javascript:alert(1)')]),u,400)
call('POST','/submissions',dict(payload=json.dumps(j),images=(io.BytesIO(b'not-image'),'a.jpg')),u,400)
pid=call('POST','/submissions',dict(payload=json.dumps(j),images=[img(),img()]),u,201)['id']
call('GET','/admin',key=other,code=401)
call('GET','/clues/'+pid,code=404)
assert call('GET','/me',key=other)['submissions']==[]
p=call('GET','/admin',key=A)['items'][0];url=p['body'][1]['image'][7:]
assert p['model']=='Example' and len(p['body'])==3
call('GET',url,code=404);call('GET',url,key=other,code=404)
assert b'remove_me' not in call('GET',url,key=u)
call('GET',url,key=A)
for action in ['merge','withdraw','reject','publish']:
 if action in ('reject','publish'):
  j['text']+='新';pid=call('POST','/submissions',j,u,201)['id']
 a=dict(action=action,note='测试审核说明',parent='NJ-001')
 call('POST','/admin/'+pid,a,other,401)
 call('POST','/admin/'+pid,a,A)
 call('POST','/admin/'+pid,a,A,409)
 if action=='merge':
  assert call('GET','/clues/NJ-001')['updates']==[pid]
  assert call('GET','/clues/'+pid)['parent']=='NJ-001'
  call('GET',url)
 elif action=='withdraw':
  assert call('GET','/clues/NJ-001')['updates']==[]
  call('GET',url,code=404)
 elif action=='reject':call('GET','/clues/'+pid,code=404)
 else:assert call('GET','/clues/'+pid)['parent']==''
assert call('GET','/stats')['community']==1
print('PASS: 38 records, 123 URLs, register, isolation, invalid data, consent, duplicate moderation, images & metadata, merge, withdrawal, reject, publish, provenance.')
