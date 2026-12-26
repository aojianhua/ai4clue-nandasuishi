'use strict';
const previewNotice='审核前公开标题、摘要、署名、账号编号、研究方式、模型、主关联和来源数量。正文、来源链接与图片仍只对你和管理员可见。请勿写入个人指控、联系方式、隐私或网址。';
function previewFields(){
 return '<section class="previewFields"><label><input type="checkbox" name="previewConsent"> 在「待合并」提前公开摘要（可选）</label><small>'+previewNotice+'</small><textarea name="preview" aria-label="待审公开摘要" placeholder="概述发现、核查方法和局限，15 至 500 字。" minlength="15" maxlength="500" hidden disabled></textarea></section>'
}
function updateBadge(){
 let node=$('[data-view=pending]');
 if(!node)return;
 node.innerHTML='待合并'+(stats.pending?'<sup>'+stats.pending+'</sup>':'')
}
function myPreview(x){
 if(x.state!=='pending')return '';
 if(x.visibility===-1)return '<p class="fine">管理员已将摘要下架，原稿仍在审核。</p>';
 if(x.visibility===1)return '<p class="fine">公开待审摘要　'+esc(x.preview)+'</p><div class="buttons">'+act('previewCopy','复制待审链接','quiet',x.id)+act('hidePreview','收回公开摘要','btn light',x.id)+'</div>';
 return '<details><summary>公开这份待审稿的摘要</summary><form data-preview="'+x.id+'"><small>'+previewNotice+'</small><textarea required minlength="15" maxlength="500" name="preview" placeholder="公开摘要"></textarea><label><input type="checkbox" required> 我同意现在公开上述信息</label><div class="error"></div><button type="submit" class="btn">公开摘要</button></form></details>'
}
function moderationPreview(x){
 if(x.state!=='pending')return '';
 return (x.flagged?'<b>已收到举报，请优先复核</b>':'')+(x.visibility===1?'<blockquote>公开待审摘要<br>'+esc(x.preview)+'</blockquote>'+act('moderate','单独下架摘要并保留原稿','btn light',x.id):'<p class="fine">'+(x.visibility===-1?'摘要已下架':'仅管理员可审阅原稿')+'</p>')
}
async function setPreview(id,text){
 await request('/me/'+id+'/preview',{preview_consent:!!text,preview:text},user);
 await mine();await refreshPending();toast(text?'摘要已公开':'已收回摘要，原稿仍在待审队列')
}
async function refreshPending(){
 stats=await request('/stats');updateBadge();
 if(mode==='pending')await pendingPage();else if(mode==='team')team()
}
let waitingQuery='',waitingCat='',waitingOrder='recent',queueRequest=0;
async function pendingPage(){
 const token=++queueRequest,id=location.pathname.startsWith('/pending/')?location.pathname.slice(9):'';
 if(!$('#queueRows'))page('REVIEW QUEUE','待合并线索','正在读取公开摘要…','');
 try{
  const feed=await request('/pending');
  if(token!==queueRequest||mode!=='pending')return;
  if(id&&rec(id)){history.replaceState(null,'','/c/'+id);route();return}
  const list=id?feed.items.filter(x=>x.id===id):feed.items;
  const header=id?'<a href="/#pending" data-view="pending" class="ref">← 全部待合并线索</a>':
  '<div class="queueSearch">'+search('queueSearch','搜索摘要、署名或编号')+'<select aria-label="筛选待审分类" id="queueCat"><option value="">全部分类</option>'+opts(cats,waitingCat)+'</select><select aria-label="待审顺序" id="queueOrder"><option value="recent">最新公开</option><option value="oldest">最早公开</option></select></div>';
  page('REVIEW QUEUE','待合并线索'+(id?'':'　'+feed.total),'这里展示投稿人主动公开的待审摘要。材料未经审核，暂不进入正式图谱。保存单条链接，收录后可沿原链接查看全文。',header+'<div id="queueRows"></div><div class="buttons">'+act('submit',I('plus')+'提交线索')+ext('/api/v1/pending','待审 API')+'</div>');
  function paint(){
   const needle=waitingQuery.trim().toLowerCase();
   let rows=id?list:list.filter(x=>(!waitingCat||waitingCat===x.category)&&JSON.stringify(x).toLowerCase().includes(needle));
   if(!id&&waitingOrder==='oldest')rows.reverse();
   $('#queueRows').innerHTML=rows.map(x=>'<article class="waiting"><div class="queueMeta"><b>待审 · 未核实</b>　'+esc(x.id)+'　/　'+x.category+'　/　'+time(x.preview_at)+'</div><h2><a href="/pending/'+x.id+'">'+esc(x.title)+'</a></h2><p>'+esc(x.summary)+'</p>'+(x.parent?'<div class="subject">'+kindMark(x.relation)+alink(x.parent)+'</div>':'')+'<div class="queueMeta">'+esc(x.author)+' · '+x.author_id+'　/　'+esc(x.method+(x.model?' · '+x.model+'（自报）':''))+'　/　附 '+x.source_count+' 项来源</div><div class="buttons">'+act('previewCopy',I('link')+'复制待审链接','quiet',x.id)+act('reportPreview','举报摘要','quiet',x.id)+'</div></article>').join('')||'<div class="noQueue"><b>'+(id?'此摘要已收回、未公开或已退回':list.length?'没有符合筛选条件的摘要':'暂无公开的待审摘要')+'</b><p>'+(id?'如已收录，请从正式线索库检索。':list.length?'可以调整分类或清空搜索。':'投稿时勾选「在待合并提前公开摘要」，其他人就能在管理员审核前看到你的发现。')+'</p></div>';
  }
  if(!id){
   $('#queueSearch').value=waitingQuery;$('#queueOrder').value=waitingOrder;
   $('#queueSearch').oninput=e=>{waitingQuery=e.target.value;paint()};
   $('#queueCat').onchange=e=>{waitingCat=e.target.value;paint()};
   $('#queueOrder').onchange=e=>{waitingOrder=e.target.value;paint()}
  }
  paint()
 }catch(err){if(mode==='pending')page('REVIEW QUEUE','待合并线索','加载失败，请刷新重试。','')}
}
