import os,sys,tempfile
sys.path.insert(0,'web')
t=tempfile.TemporaryDirectory()
A='A'*44
os.environ.update(ARCHIVE_DB=t.name,REVIEW_SECRET=A)
from app import app
c=app.test_client()
def call(path,data=None,key='',status=200):
 r=c.open('/api/v1/'+path,method='POST' if data else 'GET',json=data,headers={'Authorization':'Bearer '+key})
 assert r.status_code==status,(path,r.status_code,r.data[:150])
 return r.json
u=call('contributors',dict(name='审核用测试'),status=201)['token']
def item(parent,kind,related=[],status=201):
 return call('submissions',dict(title='讨论测试'+kind,text='仅在临时数据库测试反方研究、回应关系和跨主题来源，不在生产环境公开。'+parent+kind,focus='具体问题',category='物证',method='Agent',model='Demo',parent=parent,relation=kind,related=related,sources=[dict(url='https://example.org/source',label='模拟材料')],consent=True),u,status).get('id')
def review(pid,op='merge',status=200,**kw):
 return call('admin/'+pid,dict(action=op,note='管理员在本地做功能测试',**kw),A,status)
def one(i):return call('clues/'+i)
item('NJ-001','未知',status=400)
item('NJ-001','质疑',[dict(target='NJ-001',kind='反证')],400)
item('','质疑',status=400)
a=item('NJ-001','质疑',[dict(target='NJ-002',kind='补充')])
assert call('revision')['revision']==0
assert one('NJ-001')['responses']==[] and call('stats')['open_challenges']==0
item(a,'补充',status=409)
review(a,'publish',409)
review(a,parent='NJ-001')
assert one('NJ-001')['unresolved']==[a] and one('NJ-002')['unresolved']==[]
assert one('NJ-002')['relation_counts']['补充']==1
assert one(a)['resolution']=='待回应' and len(one(a)['targets'])==2
review(a,'resolve',409,reply='NJ-002')
b=item(a,'反证')
review(b,parent=a)
review(a,'withdraw',409)
review(a,'resolve',reply=b)
assert one(a)['resolution']=='已回应' and one(a)['unresolved']==[b]
assert one('NJ-001')['dispute']=='异议已有回应'
review(b,'withdraw',409)
review(a,'reopen')
assert len(one(a)['decision_history'])==2
assert one('NJ-001')['unresolved']==[a]
for kind in ['佐证','修正','推演','补充']:
 pid=item(b,kind)
 review(pid,parent=b)
 assert one(b)['relation_counts'][kind]==1
 assert pid in [x['id'] for x in call('clues?relation='+kind)['items']]
 if kind=='修正':assert one(b)['corrections']==[pid]
 review(pid,'withdraw')
review(b,'withdraw')
review(a,'withdraw')
assert not one('NJ-002')['responses'] and not one('NJ-001')['responses']
assert call('stats')['open_challenges']==0
print('PASS six relationships, nested disputes, private pending, cross links, history, open/reopen and dependency checks')
