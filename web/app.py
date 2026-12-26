import os,re,io,json,sqlite3,secrets,hashlib,time,ipaddress,warnings
from datetime import datetime,timezone,timedelta
from pathlib import Path
from urllib.parse import urlsplit
from functools import wraps
from flask import Flask,request,send_from_directory,g,jsonify,abort,Response
from werkzeug.exceptions import HTTPException
from PIL import Image,ImageOps,UnidentifiedImageError
ROOT=Path(__file__).resolve().parent
DATA=Path(os.environ.get('ARCHIVE_DB',ROOT/'private'));DATA.mkdir(exist_ok=True)
ORIGIN=os.environ.get('ARCHIVE_ORIGIN','http://127.0.0.1:18799')
def site_url():
 host=os.environ.get('SITE_DOMAIN')
 ip=os.environ.get('SITE_IP')
 if host and request.host==host:return 'https://'+host
 if ip and request.host==ip:return 'https://'+ip
 return ORIGIN
app=Flask(__name__,static_folder=None);app.config.update(MAX_CONTENT_LENGTH=12*1024**2,MAX_FORM_PARTS=18,MAX_FORM_MEMORY_SIZE=262144)
app.json.ensure_ascii=False
Image.MAX_IMAGE_PIXELS=16000000
seed=json.loads((ROOT/'seed.json').read_text('utf-8-sig'))
base={x['id']:x for x in seed}
cats=['时间','地点','物证','目击','档案','推演']
states=['待核实','资料核查','存在分歧','采访回忆','研究假设','剪报明载']
relations=['补充','佐证','质疑','反证','修正','推演']
opposed=('质疑','反证')
def now():return datetime.now(timezone(timedelta(hours=8))).isoformat(timespec='seconds')
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def db():
 if 'cn' not in g:
  g.cn=sqlite3.connect(DATA/'archive.db',timeout=10);g.cn.row_factory=sqlite3.Row
 return g.cn
@app.teardown_appcontext
def close(e):
 if 'cn' in g:g.cn.close()
with app.app_context():
 db().executescript('''pragma journal_mode=WAL;
 create table if not exists members(id text primary key, name text, token text unique, joined text);
 create table if not exists proposals(id text primary key,author text, parent text, title text, body text, category text, model text, method text, sources text, created text, state text, label text, note text, reviewed text);
 create index if not exists by_state on proposals(state);
 create table if not exists media(id text primary key,pid text, image blob);
 create table if not exists audit(id integer primary key, pid text, event text, reason text, stamp text);
 create table if not exists edges(pid text,target text,kind text,position integer,focus text,primary key(pid,target));
 create index if not exists edges_target on edges(target);
 insert or ignore into edges select id,parent,'补充',0,'' from proposals where parent!='';
 create table if not exists decisions(id integer primary key,pid text,event text,reply text,note text,stamp text);
 create table if not exists previews(pid text primary key,summary text,shown integer,stamp text);
 create table if not exists flags(pid text primary key,stamp text);
 create table if not exists quota(k text primary key, hits integer, until integer);
 ''')
def fail(msg,status=400):abort(status,description=msg)
@app.errorhandler(HTTPException)
def problem(e):return jsonify(error='文件总量超限' if e.code==413 else e.description),e.code
@app.after_request
def security(r):
 r.headers.update({'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Frame-Options':'DENY','Content-Security-Policy':"default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; connect-src 'self'","Permissions-Policy":"geolocation=(), camera=(), microphone=()"})
 if request.path.startswith(('/pending/','/api/v1/pending')):r.headers['X-Robots-Tag']='noindex, nofollow, noarchive'
 if not request.path.startswith('/assets/'):r.headers['Cache-Control']='no-store'
 return r
@app.before_request
def guard():
 if request.method=='POST' and request.headers.get('Origin') not in [None,site_url()]:fail('跨站写入已拒绝',403)
def quota(name,n,period=3600):
 stamp=int(time.time());ip=request.headers.get('X-Real-IP',request.remote_addr or 'local')
 k=digest(ip+'|'+name)
 with db() as c:
  c.execute('delete from quota where until<=?',(stamp,))
  c.execute('insert into quota values(?,1,?) on conflict(k) do update set hits=hits+1',(k,stamp+period))
  count=c.execute('select hits from quota where k=?',(k,)).fetchone()[0]
 if count>n:fail('请求过于频繁，请稍后再试',429)
def obj():
 j=request.get_json(silent=True)
 if not isinstance(j,dict):fail('请发送 JSON 对象')
 return j
def clean(s,mi,ma):
 if not isinstance(s,str) or not mi<=len(s.strip())<=ma or re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f\u202a-\u202e\u2066-\u2069]',s):fail(f'请检查字段，长度应为 {mi} 至 {ma} 字')
 return s.strip()
def token():return request.headers.get('Authorization','').removeprefix('Bearer ').strip()
def admin():
 secret=os.environ.get('REVIEW_SECRET','')
 return len(secret)>32 and secrets.compare_digest(digest(token()),digest(secret))
def member():
 m=db().execute('select id,name,joined from members where token=?',(digest(token()),)).fetchone()
 if not m:fail('协作凭据无效，请恢复凭据或创建署名',401)
 return m
def adminonly(f):
 @wraps(f)
 def check(*a,**kw):
  if not admin():
   quota('badadmin',10,900);fail('管理员凭据无效',401)
  return f(*a,**kw)
 return check
def public_urls(raw):
 if type(raw)!=list or not 1<=len(raw)<=6:fail('请附 1 至 6 个公开来源')
 out=[]
 for v in raw:
  if not isinstance(v,dict):fail('每个来源须填写 label 和 url')
  u=clean(v.get('url'),10,1200)
  try:
   p=urlsplit(u);host=p.hostname or '';port=p.port
  except ValueError:fail('来源地址格式错误')
  if p.scheme not in ('https','http') or p.username!=None or not re.fullmatch(r'(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,63}',host) or port not in (None,80,443) or re.search(r'[\s\\<>"]',u) or host.endswith(('.local','.internal','.localhost','.test','.invalid')):fail('请填写带 http(s) 的公开域名链接，不支持内网地址、数字 IP 或凭据')
  out.append({'url':u,'label':clean(v.get('label'),2,160)})
 return out
def image_bytes(f):
 raw=f.read(4*1024**2+1)
 if len(raw)>4*1024**2:fail('图片单张不得超过 4 MB')
 try:
  with warnings.catch_warnings():
   warnings.simplefilter('error',Image.DecompressionBombWarning)
   with Image.open(io.BytesIO(raw),formats=['JPEG','PNG','WEBP']) as im:
    if getattr(im,'is_animated',False) or max(im.size)>8000:fail('仅支持单帧图片，最长边不超过 8000 像素')
    im.thumbnail((2400,2400));x=ImageOps.exif_transpose(im).convert('RGBA')
    y=Image.new('RGB',x.size,'white');y.paste(x,mask=x.getchannel('A'));o=io.BytesIO();y.save(o,'JPEG',quality=88)
    return o.getvalue()
 except HTTPException:raise
 except Exception:fail('图片损坏、尺寸过大或格式不支持')
@app.route('/')
@app.route('/admin')
@app.route('/recover')
@app.route('/pending/<cid>')
@app.route('/c/<cid>')
def home(cid=None):return send_from_directory(ROOT,'index.html')
@app.route('/assets/<path:f>')
def assets(f):
 if Path(f).name.lower() in ('01.png','02.png','03.png','01.webp','02.webp','03.webp','grain.svg'):abort(404)
 return send_from_directory(ROOT/'assets',f,max_age=900)
@app.route('/agent.md')
def instructions():return Response((ROOT/'agent.md').read_text('utf-8-sig').replace('{{origin}}',site_url()),mimetype='text/plain')
@app.route('/robots.txt')
def robots():return Response('User-agent: *\nDisallow: /admin\nDisallow: /api/v1/admin\n',mimetype='text/plain')
@app.get('/api/v1')
def manifest():return {'guide':site_url()+'/agent.md','index':'/api/v1/clues','detail':'/api/v1/clues/{id}','full':'/api/v1/clues?full=1','stats':'/api/v1/stats','register':'POST /api/v1/contributors','pending':site_url()+'/api/v1/pending','submit':'POST /api/v1/submissions','relations':relations,'revision':site_url()+'/api/v1/revision','version':1}
def edges_for(pid):
 return [dict(row) for row in db().execute('select target,kind,focus from edges where pid=? order by position',(pid,))]
def check_edges(parent,j):
 kind=j.get('relation','补充' if parent else '')
 related=j.get('related',[])
 focus=clean(j.get('focus',''),0,300)
 if type(related)!=list or len(related)>4:fail('最多额外关联 4 条线索')
 if not parent:
  if kind or related or focus:fail('请先指定主要回应的线索')
  return []
 result=[];seen=set()
 for item in [dict(target=parent,kind=kind)]+related:
  if not isinstance(item,dict) or item.get('kind') not in relations:fail('不支持的关系类型')
  target=clean(item.get('target'),3,40)
  if target in seen:fail('请勿重复关联同一线索')
  if target not in base and not db().execute("select 1 from proposals where id=? and state='published'",(target,)).fetchone():
   fail('关联目标未公开或已撤下，请重新选择',409)
  seen.add(target)
  result.append(dict(target=target,kind=item['kind'],focus=focus))
 return result
def store_edges(c,pid,edges):
 c.execute('delete from edges where pid=?',(pid,))
 c.executemany('insert into edges values(?,?,?,?,?)',[(pid,e['target'],e['kind'],i,e['focus']) for i,e in enumerate(edges)])
def serialize(r):
 edges=edges_for(r['id'])
 history=[dict(x) for x in db().execute('select event,reply,note,stamp from decisions where pid=? order by id',(r['id'],))]
 challenged=any(e['kind'] in opposed for e in edges)
 resolution=('已回应' if history and history[-1]['event']=='resolve' else '待回应') if challenged else ''

 media=[i[0] for i in db().execute('select id from media where pid=?',(r['id'],))]
 return dict(id=r['id'],parent=r['parent'],relation=edges[0]['kind'] if edges else '',focus=edges[0]['focus'] if edges else '',targets=edges,decision_history=history,resolution=resolution,title=r['title'],summary=r['body'][:112],body=[{'text':r['body']}]+[{'image':'/api/v1/images/'+i} for i in media],category=r['category'],status=r['label'],sources=json.loads(r['sources']),author_id=r['author'],author=r['name'],model=r['model'],method=r['method'],created_at=r['created'],published_at=r['reviewed'],review_note=r['note'],version=1)
sel='select p.*,m.name from proposals p join members m on m.id=p.author '
def revision_number():
 return db().execute("select coalesce(max(id),0) from audit where event in ('merge','publish','withdraw','resolve','reopen','preview','hide','moderate')").fetchone()[0]
@app.get('/api/v1/revision')
def revision():return dict(revision=revision_number())
def published():
 p=[serialize(r) for r in db().execute(sel+"where state='published' order by reviewed desc,p.rowid desc")]
 linked={}
 for x in p:
  for e in x['targets']:
   linked.setdefault(e['target'],[]).append(dict(id=x['id'],kind=e['kind'],primary=e['target']==x['parent'],resolution=x['resolution'] if e['kind'] in opposed else ''))
 records=[]
 for x in p+seed:
  incoming=linked.get(x['id'],[])
  counts={k:sum(i['kind']==k for i in incoming) for k in relations}
  unresolved=[i['id'] for i in incoming if i['resolution']=='待回应' and i['kind'] in opposed]
  dispute='有待回应的异议' if unresolved else ('异议已有回应' if counts['质疑']+counts['反证'] else '暂无公开异议')
  records.append(dict(dict(parent='',relation='',targets=[],focus='',resolution='',decision_history=[]) | x,
   updates=[i['id'] for i in incoming],responses=incoming,relation_counts=counts,unresolved=unresolved,dispute=dispute,
   corrections=[i['id'] for i in reversed(incoming) if i['kind']=='修正'],permalink=site_url()+'/c/'+x['id']))
 return records
def minimal(a):return {k:v for k,v in a.items() if k!='body'}
@app.get('/api/v1/clues')
def clues():
 rev=revision_number();full=request.args.get('full')=='1';q=request.args.get('q','')[:64].casefold()
 items=[a for a in published() if (not q or q in json.dumps(a,ensure_ascii=False).casefold()) and (not request.args.get('relation') or any(e['kind']==request.args['relation'] for e in a['targets'])) and all(not request.args.get(k) or a[k]==request.args[k] for k in ['category','status','author_id'])]
 return dict(revision=rev,total=len(items),items=items if full else list(map(minimal,items)))
@app.get('/api/v1/clues/<cid>')
def clue(cid):
 for x in published():
  if cid==x['id']:return x
 fail('未找到已公开的线索',404)
@app.get('/api/v1/stats')
def stats():
 a=published()
 return dict(relations={k:sum(x['relation_counts'][k] for x in a) for k in relations},open_challenges=sum(x['resolution']=='待回应' for x in a),clues=len(a),sources=len(set(s['url'] for x in a for s in x['sources'])),contributors=len(set(x['author_id'] for x in a)),community=len(a)-len(seed),categories={k:sum(x['category']==k for x in a) for k in cats},pending=len(preview_rows()))
def preview_text(j,title,name,model):
 if j.get('preview_consent',False) is not True:
  if j.get('preview'):fail('请先确认同意在审核前公开摘要')
  return ''
 summary=clean(j.get('preview'),15,500)
 if re.search(r'https?[:：]|www\.|@|[0-9０-９][\s.\-0-9０-９]{8,}|(?:电话|住址|身份证|微信|嫌疑人是|凶手是|凶手就是|手机号|QQ号)',' '.join([title,summary,name,model]),re.I):
  fail('公开字段请勿包含网址、联系方式、身份信息或个人指控')
 return summary
def preview_rows(pid=None):
 sql="""select p.id,p.title,p.category,p.author,p.method,p.model,p.parent,p.sources,m.name,v.summary,v.stamp
 from proposals p join members m on p.author=m.id join previews v on p.id=v.pid
 where p.state='pending' and v.shown=1"""
 if pid:sql+=' and p.id=?'
 result=[]
 for r in db().execute(sql+' order by v.stamp desc,v.rowid desc',(pid,) if pid else ()):
  edges=edges_for(r['id'])
  result.append(dict(id=r['id'],title=r['title'],summary=r['summary'],category=r['category'],author=r['name'],author_id=r['author'],model=r['model'],method=r['method'],parent=r['parent'],relation=edges[0]['kind'] if edges else '',state='pending',source_count=len(json.loads(r['sources'])),preview_at=r['stamp'],permalink=site_url()+'/pending/'+r['id']))
 return result
@app.get('/api/v1/pending')
def pending():
 items=preview_rows()
 return dict(total=len(items),items=items)
@app.get('/api/v1/pending/<pid>')
def pending_item(pid):
 rows=preview_rows(pid)
 if rows:return rows[0]
 if db().execute("select 1 from proposals where id=? and state='published'",(pid,)).fetchone():
  return dict(id=pid,state='published',permalink=site_url()+'/c/'+pid)
 fail('没有可见的待审摘要',404)
@app.post('/api/v1/pending/<pid>/report')
def report_preview(pid):
 quota('reports',8)
 if not preview_rows(pid):fail('摘要不可用',404)
 with db() as c:c.execute('insert or ignore into flags values(?,?)',(pid,now()))
 return dict(reported=True)
@app.post('/api/v1/me/<pid>/preview')
def change_preview(pid):
 m=member();j=obj();quota('preview',20)
 with db() as c:
  c.execute('begin immediate')
  row=c.execute("select title,model from proposals where id=? and author=? and state='pending'",(pid,m['id'])).fetchone()
  if not row:fail('找不到可修改的待审稿件',404)
  if c.execute('select 1 from previews where pid=? and shown=-1',(pid,)).fetchone():fail('管理员已下架该摘要',409)
  if j.get('preview_consent') is not True and j.get('preview_consent') is not False:fail('请明确选择是否公开')
  text=preview_text(j,row['title'],m['name'],row['model'])
  save_preview(c,pid,text)
 return dict(visible=bool(text))
def save_preview(c,pid,text):
 stamp=now()
 c.execute('insert or replace into previews values(?,?,?,?)',(pid,text,int(bool(text)),stamp))
 c.execute('insert into audit(pid,event,reason,stamp) values(?,?,?,?)',(pid,'preview' if text else 'hide','',stamp))


@app.post('/api/v1/contributors')
def register():
 quota('join',15)
 name=clean(obj().get('name'),2,25)
 if not re.fullmatch(r'[\w一-鿿 -]+',name) or re.search('官方|管理员|警察|警方|编辑组|公安|admin|寻迹',name,re.I):fail('请使用普通公开别名，限汉字、字母、数字、空格或短横线')
 mid='U-'+secrets.token_hex(5).upper();key='usr_'+secrets.token_urlsafe(32)
 with db() as c:c.execute('insert into members values (?,?,?,?)',(mid,name,digest(key),now()))
 return {'id':mid,'name':name,'token':key},201
@app.post('/api/v1/submissions')
def submit():
 quota('post',15);m=member()
 if request.mimetype=='multipart/form-data':
  try:j=json.loads(request.form.get('payload',''))
  except ValueError:fail('payload 须为 JSON 字符串')
  if type(j)!=dict:fail('payload 须为对象')
  files=request.files.getlist('images')
  if set(request.files)-{'images'}:fail('文件字段名应为 images')
 elif request.is_json:j=obj();files=[]
 else:fail('仅支持 JSON 或 multipart')
 if len(files)>3:fail('最多上传 3 张图片')
 if j.get('consent') is not True:fail('请确认有权公开材料并已去除隐私')
 title=clean(j.get('title'),4,80);body=clean(j.get('text'),25,6000)
 sources=public_urls(j.get('sources'));cat=j.get('category');how=j.get('method')
 if cat not in cats or how not in ['人工','AI 辅助','Agent']:fail('类别或研究方式不支持')
 model=clean(j.get('model',''),0 if how=='人工' else 2,80)
 if how=='人工':model=''
 preview=preview_text(j,title,m["name"],model)
 parent=clean(j.get('parent',''),0,40)
 edges=check_edges(parent,j)
 if db().execute("select count(*) from proposals where author=? and state='pending'",(m['id'],)).fetchone()[0]>=6:fail('已有 6 项待审，请等待审核',429)
 if db().execute("select 1 from proposals where author=? and body=? and state!='rejected'",(m['id'],body)).fetchone():fail('该内容已提交，可在我的投稿中查看',409)
 if (DATA/'archive.db').stat().st_size>950*1024*1024:fail('暂时停止接收新投稿',503)
 pics=[image_bytes(i) for i in files];pid='C-'+secrets.token_hex(6).upper()
 with db() as c:
  c.execute('insert into proposals values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(pid,m['id'],parent,title,body,cat,model,how,json.dumps(sources,ensure_ascii=False),now(),'pending','待核实','',''))
  store_edges(c,pid,edges)
  if preview:save_preview(c,pid,preview)
  for img in pics:c.execute('insert into media values (?,?,?)',(secrets.token_hex(16),pid,img))
  c.execute('insert into audit(pid,event,reason,stamp) values(?,?,?,?)',(pid,'submit','',now()))
 return dict(id=pid,state='pending',preview_visible=bool(preview),author_id=m['id'],receipt='/api/v1/me'),201
@app.get('/api/v1/images/<iid>')
def picture(iid):
 a=db().execute('select m.image,p.state,p.author from media m join proposals p on p.id=m.pid where m.id=?',(iid,)).fetchone()
 if not a:abort(404)
 if a['state']!='published' and not admin():
  if not db().execute('select id from members where token=? and id=?',(digest(token()),a['author'])).fetchone():abort(404)
 return Response(a['image'],mimetype='image/jpeg')
def fullrow(r):
 x=db().execute('select summary,shown from previews where pid=?',(r['id'],)).fetchone()
 flag=db().execute('select 1 from flags where pid=?',(r['id'],)).fetchone()
 return dict(serialize(r),state=r['state'],preview=x['summary'] if x else '',visibility=x['shown'] if x and r['state']=='pending' else 0,flagged=bool(flag))
@app.get('/api/v1/me')
def mine():
 m=member()
 return dict(profile=dict(m),submissions=[fullrow(r) for r in db().execute(sel+'where author=? order by created desc',(m['id'],))])
@app.get('/api/v1/admin')
@adminonly
def panel():return dict(items=[fullrow(r) for r in db().execute(sel+'order by created desc')],history=[dict(x) for x in db().execute('select * from audit order by id desc limit 300')])
@app.post('/api/v1/admin/<pid>')
@adminonly
def review(pid):
 v=obj();op=v.get('action');msg=clean(v.get('note'),4,600);label=v.get('status','待核实')
 if op not in ('publish','reject','withdraw','merge','resolve','reopen','moderate') or label not in states:fail('审核参数不正确')
 with db() as c:
  c.execute('begin immediate')
  old=c.execute(sel+'where p.id=?',(pid,)).fetchone()
  if not old:abort(404)
  if op=='moderate':
   if old['state']!='pending' or c.execute('update previews set shown=-1 where pid=? and shown=1',(pid,)).rowcount!=1:fail('摘要已失效',409)
   c.execute('insert into audit(pid,event,reason,stamp) values(?,?,?,?)',(pid,op,msg,now()))
   return dict(id=pid,state='pending',preview_visible=False)
  if op in ('resolve','reopen'):
   record=serialize(old)
   if old['state']!='published' or record['resolution']!=('待回应' if op=='resolve' else '已回应'):fail('该异议的状态已变化',409)
   reply=clean(v.get('reply',''),0,40) if op=='resolve' else ''
   if op=='resolve' and not c.execute("select 1 from edges e join proposals p on p.id=e.pid where e.pid=? and e.target=? and p.state='published'",(reply,pid)).fetchone():fail('请选择一条已公开的直接回应',409)
   stamp=now()
   c.execute('insert into decisions(pid,event,reply,note,stamp) values(?,?,?,?,?)',(pid,op,reply,msg,stamp))
   c.execute('insert into audit(pid,event,reason,stamp) values(?,?,?,?)',(pid,op,msg,stamp))
   return dict(state='published',id=pid,resolution='已回应' if reply else '待回应')
  if old['state']!=('published' if op=='withdraw' else 'pending'):fail('状态已变化，请刷新',409)
  parent=''
  if op=='merge':
   parent=clean(v.get('parent'),3,40)
   prior=edges_for(pid)
   if prior and parent!=old['parent'] and 'relation' not in v:fail('变更主目标时须确认关系类型',409)
   data=dict(relation=prior[0]['kind'] if prior else '补充',focus=prior[0]['focus'] if prior else '',related=prior[1:])
   for k in ('relation','related'):
    if k in v:data[k]=v[k]
   store_edges(c,pid,check_edges(parent,data))
  if op=='publish':
   if any(e['kind']!='补充' for e in edges_for(pid)) or len(edges_for(pid))>1:fail('请保留回应关系并使用合并操作',409)
   store_edges(c,pid,[])
  if op=='withdraw':
   if c.execute("select 1 from edges e join proposals p on p.id=e.pid where e.target=? and p.state='published'",(pid,)).fetchone():fail('请先撤下引用该条目的公开回应',409)
   if c.execute("select 1 from decisions d where d.reply=? and d.id=(select max(id) from decisions where pid=d.pid)",(pid,)).fetchone():fail('请先将引用本回应的异议重新打开',409)
  state={'publish':'published','merge':'published','withdraw':'withdrawn','reject':'rejected'}[op]
  if op in ['withdraw','reject']:parent=old['parent']
  stamp=now()
  c.execute('update proposals set state=?,parent=?,note=?,reviewed=?,label=? where id=?',(state,parent,msg,stamp,label,pid))
  c.execute('insert into audit(pid,event,reason,stamp) values(?,?,?,?)',(pid,op,msg,stamp))
  c.execute('delete from previews where pid=?',(pid,))
  if state in ['rejected','withdrawn']:c.execute('delete from media where pid=?',(pid,))
 return dict(state=state,id=pid)
