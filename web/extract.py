from docx import Document
from docx.text.paragraph import Paragraph
from docx.oxml.ns import qn
import re,json,zipfile
from pathlib import Path
from lxml import etree
dest=Path('web/assets')
fn=dest/'archive.docx'
doc=Document(fn); blocks=list(doc.iter_inner_content())
assert blocks[201].text.startswith('同学记得')
refs=json.loads(Path('web/refs.json').read_text('utf8'))
notes={int(n.get(qn('w:id'))):[int(i) for i in re.findall(r'\[(\d+)\]',''.join(n.itertext()))] for n in etree.fromstring(zipfile.ZipFile(fn).read('word/footnotes.xml'))}
# category, status, image tile, source blocks, extra citations, title, description
data="""物证/剪报明载/9/48-57/1/警方悬赏中的三只包/剪报明确了作案时的使用者，却仍在寻找此前拥有这些包的人。
时间/存在分歧/0/11-15/1,3/失踪那天，是 9 日还是 10 日？/两种日期相差一天。关键是她是否在 10 日亲自请过假。
地点/待核实/3/89-96/23/南园周边的发现地点/把校门、街巷和报道中的九处地名放回同一张地图。
时间/采访回忆/2/10,16-18,201/2,4/一封署名“小妹”的信/1 月 5 日的落款、同学的回忆，以及旧书中可能留下的交往记录。
物证/存在分歧/11/74-76/1/天津路的牛仔布背包/两篇复盘只有标签描述不同，余下 62 个字符完全相同。
档案/资料核查/4/34-39/4/两份容易混淆的报纸启事/1 月 21 日的认尸启事与后来悬赏，版次和披露范围各不相同。
时间/资料核查/6/112-115/14,15/那场大雪何时停下？/逐时对照南京气象站与报纸记录，区分积雪、降雪和见报日期。
目击/采访回忆/8/24-26/1,17/零钱、校门与购物说法/出门时手持零钱的转述，离确认实际去向还差一次独立目击。
目击/存在分歧/1/27-29/1,3,5/外套的底色与红格/家属、悬赏文字和教师对照片的回忆，需要分开辨认。
目击/待核实/5/30-33,45-46/5/第一版校内公告/最早的目击反馈发生在公告之前，还是在看过照片之后？
时间/资料核查/0/19-22/12,13,14/傍晚五点的光线/两天日落相差不到一分钟，气温与辨认条件也不能单独定日。
物证/存在分歧/10/58-59,54/1/桂林图案与仿牛筋枕头包/帆布与人造革互相矛盾，上海旅游图案的对应关系也尚未落实。
物证/资料核查/4/60-63/1/三种翻拍是否是同一张照片/比对版面、倾角、折页与图像特征，检查不同清晰度版本的来源。
物证/待核实/2/64-68/2,17/聚会后的行李与交接/1 月 7 日外宿、8 日返校。需要何种记录才能辨认同一件物品？
推演/研究假设/9/69-72/1/两两都有关联，三只合看呢？/一个虚构例子解释，为什么可接触物品的人数不能推出参与人数。
物证/资料核查/11/77-78,85-87/1/三件旧包的年代筛查/周年纪念品、红黑手提袋和白色仿皮包，哪些条件对不上？
物证/资料核查/10/79-84/1/中旅社的流通渠道/核对江苏的旅行社记录、旅游订货会与会议批量订制资料。
地点/存在分歧/6/97-100/3,5/最初发现、报警与提取/华侨路和大锏银巷的说法分别从哪里来？清洁工和受询问者是否相同？
地点/待核实/7/101-105/10/天津路校门旁的公交站/95 路开线年份与案发年份不同。旧地图还需核对当年的线路表。
地点/资料核查/3/106-110/19,21/1996 年的南园和校园录像/雪景录像有校友活动记录。旧照片能复原哪些建筑和道路？
时间/资料核查/6/116-121/0/环卫清扫与清运班次/地方志记载的分工，不能直接替代案发当天的派工单。
推演/研究假设/7/122-124,100/5/分日发现能否证明再次到场？/集中放置、分时到场和中途移动，需要不同的独立材料来区分。
地点/资料核查/10/126-129/23/流传的三角形地图/两幅图的作者、底图和图钉相同。三角形顶点并未对准发现标记。
地点/资料核查/0/130-133/23/“新街口西边约 800 米”/直线与沿路折线会指向不同路口。重新测量三组参照位置。
地点/资料核查/3/134-139/23/加入水佐岗，中心移动了 716 米/改变路名或道路取点，距离排序随之变化。不能据此定位住所。
地点/待核实/6/140-143/0/华侨路西端当时有工地吗？/土地登记、工程许可、地下工程与交付日期各能说明什么？
推演/研究假设/1/145-147/1,5,17/从接触到事后行为/把接触、冲突、预谋、财物和参与人数拆成可以分别检验的问题。
推演/研究假设/11/148-152/2,5,21/室内空间、工具与周末/同住关系不等于特定日期的实际在场情况。房间与共用设施也应分开。
推演/研究假设/5/153-158/24,25,26,27/人物画像的依据与修正/上海、日本与国内其他城市的研究，不能据此确定个案年龄、职业或关系。
推演/研究假设/7/159-161/5,27/自行车和固定活动区域/居住、工作与探访都能解释对一处地方的熟悉，尚无排查全表。
档案/资料核查/4/40-44/2,5/相隔八年的两篇报道/聚餐、保洁员和印花床单的文字比对。相同叙述不增加独立证人。
物证/待核实/9/163-168/2,5/床单、指纹和火药传言/追查网络汇编的引用关系，区分传言、亲属采血与现场检验。
档案/资料核查/5/169-173/0/早期论坛的转载链/从天涯转载、小百合建站时间和索引追查说法的形成顺序。
档案/资料核查/4/174-177/6,7,8,9/历次公开回应与另案辨别/分别核对追查表态、网络传闻、南医大另案和改编纠纷。
档案/待核实/5/182-186/5/校内档案的可能去向/自然年度和教学年度目录、移交清册及声像材料如何对应？
档案/待核实/4/187-189/0/哪些报纸整版仍待核实？/头版中缝、第二版和邻栏标题能帮助定位旧报纸。
档案/资料核查/11/190-196/24/235 条刑侦与法医学题录/三个刊物中有 208 条带摘要，六条检索命中均列出供复查。
推演/待核实/2/2-3,7,179-181,197-200/1,5/最值得补齐的五类记录/从直接接触、物品流转和现场记录入手，逐项检查来源是否独立。"""
seen=set();out=[]
for n,line in enumerate(data.splitlines(),1):
 cat,status,tile,idx,extra,title,summary=line.split('/')
 cites={};body=[];nums=set(map(int,extra.split(',')))-{0}
 def cite(url,t):
  if url.startswith('http'):cites[url]=t.strip()
 def txt(q):
  for l in q.hyperlinks:cite(l.url,l.text)
  for element in q._p.xpath('.//w:footnoteReference'):nums.update(notes[int(element.get(qn('w:id')))])
  return q.text.replace('下方的','下方的').replace('见第九节','见“床单、指纹和火药传言”').replace('见图 1','见悬赏剪报').replace('下表合读','下表合读')
 for part in idx.split(','):
  a,*b=map(int,part.split('-'))
  for i in range(a,(b or [a])[0]+1):
   x=blocks[i];seen.add(i)
   if i==49:body.append({'image':'/assets/notice.jpg'})
   elif i==90:body.append({'image':'/assets/map.png'})
   elif isinstance(x,Paragraph):body.append({'h' if x.style.name.startswith('Heading') else 'text':txt(x)})
   else:body.append({'table':[[txt(c.paragraphs[0]) for c in row.cells] for row in x.rows]})
 for k in sorted(nums):
  r=refs[k-1];cite(r['url'],r['author']+'《'+r['title']+'》 '+r['date'])
 assert cites,(n,title)
 out.append(dict(id=f'NJ-{n:03}',category=cat,status=status,tile=int(tile),title=title,summary=summary,body=body,sources=[dict(url=url,label=v) for url,v in cites.items()],author='寻迹编辑组',author_id='archive',model='OpenAI Codex（历史版本未记录）',method='编辑整理',created_at='2026-12-26T00:00:00+08:00',version=1))
print('omitted',[(i,blocks[i].text[:8]) for i in range(9,202) if i not in seen])
print(len(out),len(set(s['url'] for x in out for s in x['sources'])))
Path('web/seed.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf8')
# Optionally regenerate the display layer from an OpenStreetMap Overpass export.
raw=Path('nanjing.json')
if raw.is_file():
 roads=[]
 for w in json.load(open(raw,encoding='utf8'))['elements']:
  if 'geometry' in w:
   roads.append([w['tags'].get('name',''),[[round((p['lon']-118.775)*94353),round((p['lat']-32.05)*110900)] for p in w['geometry']]])
 (dest/'roads.json').write_text(json.dumps(roads,ensure_ascii=False),encoding='utf8')
