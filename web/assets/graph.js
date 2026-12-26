'use strict';
let disposeGraph=()=>{},disposeScene=()=>{};
const branches=[
 ['时间','时间线索','watch'],['目击','目击记录','eye'],['地点','地点分布','location'],
 ['物证','物证线索','bag'],['档案','文献档案','files'],['推演','研究推演','nodes']
];
const shortNames=['','悬赏中的三只包','失踪日期之争','南园周边发现地','署名“小妹”的信','天津路牛仔布背包','两份报纸启事','积雪与降雪时间','校门与购物说法','外套颜色与红格','第一版校内公告','傍晚五点的光线','桂林图案枕头包','三种翻拍的比对','聚会与行李交接','三只包的关联','旧包年代筛查','中旅社流通渠道','发现与报警顺序','天津路公交站','南园校园录像','环卫清运班次','分日发现与折返','三角形地图','新街口以西','水佐岗与中心点','华侨路工地','接触与后续行为','室内空间与工具','人物画像的局限','自行车与活动区','相隔八年的报道','床单与痕迹传言','早期论坛转载链','历次公开回应','校内档案去向','报纸整版核查','法医学期刊题录','五类待补记录'];
const graphIcons={
 watch:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 6v6l4 2',eye:'M1.4 12Q12 -3 22.6 12 12 27 1.4 12zM15.5 12a3.5 3.5 0 1 1-7 0 3.5 3.5 0 0 1 7 0',
 location:'M12 22s8-8 8-13a8 8 0 00-16 0c0 5 8 13 8 13zM15 9a3 3 0 11-6 0 3 3 0 01 6 0',
 bag:'M4 7h16q1 0 1 1l1 11q0 1-1 1H3q-1 0-1-1L3 8q0-1 1-1M8 9V6a4 4 0 018 0v3M3 13h18M10 13v2h4v-2',
 files:'M2 7V5q0-1 1-1h6l3 3h9q1 0 1 1v10q0 2-2 2H4q-2 0-2-2V7zM2 10h20',
 nodes:'M15 5a3 3 0 11-6 0 3 3 0 0 1 6 0M8 18a3 3 0 11-6 0 3 3 0 0 1 6 0M22 18a3 3 0 11-6 0 3 3 0 0 1 6 0M10.5 8 6 15M13.5 8 18 15M8 18h8',
 filter:'M3 7h10M17 7h4M3 17h4M11 17h10M17 7a2 2 0 11-4 0 2 2 0 0 1 4 0M11 17a2 2 0 11-4 0 2 2 0 0 1 4 0',
 mode:'M12 12 5 6M12 12l7-7M12 12l6 6M12 12l-7 6M15 12a3 3 0 11-6 0 3 3 0 0 1 6 0M7 5a2 2 0 11-4 0 2 2 0 014 0M21 5a2 2 0 11-4 0 2 2 0 0 1 4 0M21 19a2 2 0 11-4 0 2 2 0 014 0M7 19a2 2 0 11-4 0 2 2 0 014 0',
 minus:'M5 12h14',fit:'M3 9V4h5m8 0h5v5m0 6v5h-5m-8 0H3v-5M15 12a3 3 0 11-6 0 3 3 0 0 1 6 0',
 full:'M9 3H3v6M3 3l7 7M15 21h6v-6m0 6-7-7',back:'M20 12H4m7-7-7 7 7 7',
 cursor:'M4 4l6 17 2.5-8.5L21 10 4 4z',help:'M21 12a9 9 0 11-18 0 9 9 0 0 1 18 0M9 9a3 3 0 116 0c0 2-3 2-3 5M12 17h.01',
 command:'M4 5l7 7-7 7M13 19h7'
};
function tool(icon,label,key=icon){
 return '<button class="tool" type="button" title="'+label+'" aria-label="'+label+'" data-tool="'+key+'">'+I(icon)+'</button>'
}
function home(){
 disposeGraph();Object.assign(icons,graphIcons);
 app.innerHTML='<section class="workspace">'+
 '<div class="casehead"><div class="caseNo"><i></i>NANJING　/　1996.01</div><h1>南大刁爱青案</h1><div class="metrics"><b>'+stats.clues+'</b> 条线索<span></span><b>'+stats.sources+'</b> 个来源<span></span><b>'+stats.contributors+'</b> 位贡献者</div>'+
 '<div class="buttons">'+act('prompt',I('command')+'复制给 Agent')+act('guide','协作指南'+I('out'),'quiet')+'</div></div>'+
 '<div class="deskTools"><div class="lookup">'+search('find','搜索线索或编号')+'<kbd>/</kbd></div><div class="toolset">'+tool('filter','筛选线索')+'</div><div class="toolset">'+tool('mode','图谱视图','graph')+tool('list','列表视图')+'</div></div>'+
 '<div id="facet" hidden><strong>线索主题</strong><div>'+['全部',...cats].map(v=>act('cat',v,'chip',v)).join('')+'</div><strong>证据类型</strong><select id="status" aria-label="按依据筛选"><option value="">全部依据</option>'+opts(states,filter)+'</select>'+act('reset','清除筛选','quiet')+'</div>'+
 '<div class="stage"></div></section>';
 const space=$('.workspace'),input=$('#find'),facet=$('#facet'),controller=new AbortController(),optsEvent={signal:controller.signal};
 input.value=query;
 input.oninput=()=>{query=input.value;renderGraph()};
 $('#status').onchange=e=>{filter=e.target.value;facet.hidden=true;renderGraph()};
 space.querySelector('[data-tool=filter]').onclick=()=>{facet.hidden=!facet.hidden};
 for(let k of ['graph','list'])space.querySelector('[data-tool='+k+']').onclick=()=>{layout=k;if(k==='graph'&&query){input.value=query=''}renderGraph()};
 document.addEventListener('pointerdown',e=>{if(!e.target.closest('#facet,[data-tool=filter]'))facet.hidden=true},optsEvent);
 document.addEventListener('keydown',e=>{
  if(document.querySelector('dialog[open]')||e.ctrlKey||e.metaKey||e.altKey)return;
  if(e.key==='/'&&e.target!==input){e.preventDefault();input.focus();input.select()}
  if(e.key==='Escape'){if(!facet.hidden)facet.hidden=true;else if(query||sel!=='全部'||filter){query=filter=input.value=$('#status').value='';sel='全部';input.blur();renderGraph()}else if(space.classList.contains('wide'))space.classList.remove('wide')}
 },optsEvent);
 disposeGraph=()=>{controller.abort();disposeScene();disposeGraph=()=>{}};
 renderGraph()
}
function renderGraph(){
 disposeScene();
 let l=all.filter(x=>(sel==='全部'||x.category===sel)&&(!filter||x.status===filter)&&(!query.trim()||x.search.includes(query.trim().toLowerCase())||labelFor(x).toLowerCase().includes(query.trim().toLowerCase())));
 const stage=$('.stage'),isList=layout==='list'||!!query.trim(),filtered=sel!=='全部'||!!filter;
 for(let el of document.querySelectorAll('.chip'))el.classList.toggle('on',el.dataset.val===sel);
 for(let el of document.querySelectorAll('.deskTools [data-tool]'))el.classList.toggle('on',el.dataset.tool==='filter'?filtered:el.dataset.tool===(isList?'list':'graph'));
 $('.workspace').classList.toggle('listed',isList);
 $('.lookup kbd').hidden=!!query;
 const back=filtered||query.trim()?act('reset',I('back')+'全部线索','backBtn'):'';
 let conditions=[sel==='全部'?'':sel,filter].filter(Boolean).map(esc).join(' · ');
 if(isList){
  stage.innerHTML='<div class="flatlist"><div class="listinfo">'+back+' '+conditions+'　'+l.length+' 条线索</div>'+l.map(x=>'<a class="record" data-clue="'+x.id+'" href="/c/'+x.id+'"><span>'+esc(x.id)+'</span><span>'+x.category+'</span><strong>'+(x.relation?kindMark(x.relation):'')+esc(x.title)+'</strong><span>'+x.status+'</span><span>'+x.sources.length+' 个来源</span>'+I('out')+'</a>').join('')+(!l.length?'<div class="empty">没有匹配的线索</div>':'')+'</div>';return
 }
 stage.innerHTML='<div class="viewport" aria-label="线索关系图"><div class="plane"></div></div>'+
 '<div class="readout">'+back+(conditions?'<b>'+conditions+' · '+l.length+'</b>':'')+'</div>'+
 '<div class="legend">'+tool('help','图谱使用说明')+'<span><i class="solid"></i>主题</span><span><i></i>线索</span><span><i class="hollow"></i>待核实</span></div>'+
 '<div class="canvasTools"><div class="toolset">'+tool('minus','缩小')+'<button data-tool="percent" title="复位">100%</button>'+tool('plus','放大')+'</div><div class="toolset">'+tool('fit','适应画布')+tool('full','切换全屏画布')+'</div></div>'+
 '<div class="hoverInfo" hidden></div>';
 const viewport=$('.viewport'),plane=$('.plane'),info=$('.hoverInfo'),space=$('.workspace');
 let stop=()=>{},rAF=0,observer=new ResizeObserver(()=>{cancelAnimationFrame(rAF);rAF=requestAnimationFrame(rebuild)});
 function rebuild(){
  stop();stop=drawNetwork(viewport,plane,info,l);
 }
 observer.observe(viewport);
 stage.querySelector('[data-tool=full]').onclick=()=>{space.classList.toggle('wide');window.scrollTo(0,0)};
 stage.querySelector('[data-tool=help]').onclick=()=>box(modal,'图谱使用说明','<h2>从主题走向原始资料</h2><p>点选黑色主题节点展开分支，点选小节点查看原文、来源与署名。空心节点表示待核实，实心节点也可能是研究假设或存在分歧的材料。</p><p>主题下展示主线索。带 + 数字的节点可展开多层回应，最近 24 小时有新材料的节点会轻微闪动。列表可查所有独立编号。点选中央数字可返回全图。</p><p>拖动画布平移，用滚轮、双指或加减按钮缩放。按 / 搜索，Esc 退出筛选。右上角可切换到文字列表。</p>');
 disposeScene=()=>{observer.disconnect();cancelAnimationFrame(rAF);stop();disposeScene=()=>{}}
}
function labelFor(x){return x.author_id==='archive'?shortNames[Number(x.id.slice(3))]||x.title:x.title}

function drawNetwork(viewport,plane,info,l){
 const w=viewport.clientWidth,h=viewport.clientHeight,mobile=w<940,small=w<=680;
 const ids=new Set(l.map(r=>r.id));
 const visible=l.filter(r=>!r.parent||!ids.has(r.parent));
 const groups=branches.map(([name,title,icon],i)=>({name,title,icon,i,items:visible.filter(x=>x.category===name)})).filter(g=>g.items.length);
 const focused=sel!=='全部'||groups.length===1;
 const bottomOf=selector=>$(selector).getBoundingClientRect().bottom-viewport.getBoundingClientRect().top;
 let top=Math.max(bottomOf('.casehead')+32,bottomOf('.deskTools')+23);
 if(filter||sel!=='全部')top=Math.max(top,bottomOf('.readout')+31);
 let low=h-(small?81:89),cy=(top+low)/2,cx=w/2,html='',wires='',flow='',count=0;
 const mono=n=>String(n).padStart(2,'0');
 const compact=mobile&&!focused;
 let centerY=cy-(mobile?0:20);
 function path(d,i,id,main=false){
  let n='wire'+(++count),data=' data-branch="'+i+'" '+(id?'data-id="'+id+'"':'');
  wires+='<path id="'+n+'" class="'+(main?'trunk':'twig')+'" '+data+' d="'+d+'" pathLength="1"/>';
  if((main||count%3===0)&&!matchMedia('(prefers-reduced-motion:reduce)').matches)
   flow+='<circle r="'+(main?2.6:1.75)+'" fill="#151515" '+data+'><animateMotion dur="'+(main?5+count%4:4+count%3)+'s" begin="-'+(count*1.167%5)+'s" repeatCount="indefinite" path="'+d+'"/></circle>';
 }
 function bend(x,y,X,Y,k=.5){let dx=(X-x)*k;return 'M'+x+' '+y+' C'+(x+dx)+' '+y+' '+(X-dx)+' '+Y+' '+X+' '+Y}
 function pos(x,y){return 'style="left:'+x+'px;top:'+y+'px"'}
 function hub(g,x,y){
  html+='<button '+pos(x,y)+' class="hub" data-branch="'+g.i+'" data-act="'+(focused?'reset':'cat')+'" data-val="'+(focused?'全部':g.name)+'" aria-label="'+(focused?'返回全部线索':g.title+'，'+g.items.length+' 条')+'"><i>'+I(g.icon)+'</i><span>'+g.title+' <em>'+mono(g.items.length)+'</em></span></button>'
 }
 function leaf(g,x,y,r,sign,showText){
  const txt=labelFor(r),limit=small||!focused?9:16,name=txt.length>limit?txt.slice(0,limit-1)+'…':txt;
  const hasReplies=r.responses.length>0;
  const children=new Set(),todo=r.updates.slice();let active=recent(r);
  while(todo.length){let id=todo.pop();if(children.has(id))continue;children.add(id);let child=rec(id);active=active||recent(child);todo.push(...child.updates)}
  html+='<a '+pos(x,y)+' class="leaf '+(active?'fresh ':'')+(sign===1?'right':'left')+(r.status==='待核实'?' unknown':'')+(showText?'':' dotOnly')+'" data-branch="'+g.i+'" data-id="'+r.id+'" data-clue="'+r.id+'" href="/c/'+r.id+'" aria-label="'+esc(r.title)+'"><i></i>'+(showText?'<span>'+esc(name)+'</span>':'')+'</a>';
  if(hasReplies)html+='<button class="branchCount '+(sign>0?'goRight':'goLeft')+'" '+pos(x,y)+' data-act="family" data-val="'+r.id+'" title="查看回应分支" aria-label="查看'+esc(r.title)+'的回应分支">+'+children.size+'</button>'
 }
 if(!groups.length){plane.innerHTML='<div class="empty">没有匹配的线索　'+act('reset','清除筛选','ref')+'</div>';return ()=>{}}
 if(focused){
  let g=groups[0],x=small?w*.17:w*.31,side=small?w*.40:w*.6,n=g.items.length,gap=Math.min(62,(low-top)/Math.max(1,Math.min(n,10)-1));
  cy=(top+low)/2;hub(g,x,cy);
  g.items.forEach((r,k)=>{let y=cy+(k-(n-1)/2)*gap,X=side+(small?14:50)*Math.cos(k*.92);path(bend(x,cy,X,y),g.i,r.id);leaf(g,X,y,r,1,true)})
 }else{
  html+='<button class="orb" data-act="reset" aria-label="显示全部线索并复位" title="显示全部线索并复位" '+pos(cx,centerY)+'><strong>'+l.length+'</strong><span>条线索</span></button>';
  for(let sign of [-1,1]){
   let list=groups.filter(g=>sign===-1?g.i<3:g.i>=3);
   let h0=mobile||sign===-1?top:Math.max(bottomOf('.deskTools')+34,filter?bottomOf('.readout')+29:0),h1=low,total=list.reduce((n,g)=>n+g.items.length,0);
   const available=(h1-h0)/(Math.max(total-1,1)+1.65*(list.length-1));
   let gap=mobile?0:Math.min(available,42);
   const dense=!mobile&&gap<18;
   let start=(h0+h1-gap*(total-1+1.65*(list.length-1)))/2;
   list.forEach((g,j)=>{
    let n=g.items.length,mid=(n-1)/2,t=j-(list.length-1)/2;
    let yy=compact?cy+t*(low-top)*.374:start+mid*gap;
    let y=compact?yy:yy+(centerY-yy)*.145-6;
    let x=cx+sign*w*(compact?(t===0?.295:.20):[.151,.202,.162,.16,.208,.15][g.i]);
    let launch=centerY+(y-centerY)*.055;
    const d=bend(cx,launch,x,y,.58);
    path(d,g.i,null,true);hub(g,x,y);
    g.items.forEach((r,k)=>{
     let Y=compact?yy+(k-mid)*Math.min((low-top)*.29/Math.max(1,n-1),29):start+gap*k;
     let ratio=(k-mid)/Math.max(mid,1),swing=Math.sin(g.i*5+k*1.84);
     let X=compact?cx+sign*w*(.442-.032*ratio*ratio+.015*swing):cx+sign*(w*(.348-.04*ratio*ratio+.019*swing)+(j===1?12:0));
     if(!compact)X=cx+sign*Math.min(Math.abs(X-cx),w/2-Math.max(144,Math.min(185,w*.135)));
     path(bend(x,y,X,Y,.52),g.i,r.id);leaf(g,X,Y,r,sign,!compact&&!dense)
    });
    start+=gap*(n+.65)
   })
  }
 }
 plane.className='plane'+(compact?' compact':'')+(focused?' focused':'');
 plane.innerHTML='<svg class="wires" width="'+w+'" height="'+h+'" aria-hidden="true">'+wires+flow+'</svg>'+html;
 const abort=new AbortController(),ev={signal:abort.signal};
 const clearHighlight=()=>{info.hidden=true;plane.classList.remove('hovered');for(let a of plane.querySelectorAll('.lit,.precise'))a.classList.remove('lit','precise')};
 function highlight(a){
  clearHighlight();if(!a||mobile||matchMedia('(hover:none)').matches)return;
  let b=a.dataset.branch,id=a.dataset.id;plane.classList.add('hovered');
  for(let v of plane.querySelectorAll('[data-branch="'+b+'"]')){v.classList.add('lit');if(id&&v.dataset.id===id)v.classList.add('precise')}
  if(!id)return;
  let r=rec(id),rect=a.getBoundingClientRect(),base=viewport.getBoundingClientRect();
  info.innerHTML='<small>'+esc(r.id)+'　/　'+r.status+'　/　'+r.sources.length+' 个来源</small><strong>'+esc(r.title)+'</strong>';
  info.hidden=false;const X=rect.left-base.left,Y=rect.top-base.top;
  info.style.left=Math.max(8,Math.min(w-info.offsetWidth-10,X>w/2?X-info.offsetWidth-20:X+rect.width+20))+'px';
  info.style.top=Math.max(10,Math.min(h-info.offsetHeight-10,Y-info.offsetHeight/2+10))+'px'
 }
 plane.onpointerover=e=>{let a=e.target.closest('a,button.hub');if(a&&!a.contains(e.relatedTarget))highlight(a)};
 plane.onpointerout=e=>{let a=e.target.closest('a,button.hub');if(a&&!a.contains(e.relatedTarget))clearHighlight()};
 const field=$('.stage'),percent=field.querySelector('[data-tool=percent]');
 let z=1,dx=0,dy=0,drag=false,swallow=false,contacts=new Map(),base=null;
 function move(){
  plane.style.transform='translate('+dx+'px,'+dy+'px) scale('+z+')';
  percent.textContent=Math.round(z*100)+'%';clearHighlight()
 }
 function scale(f,x=w/2,y=h/2){
  let nz=Math.max(.5,Math.min(3,z*f));dx=x-(x-dx)*nz/z;dy=y-(y-dy)*nz/z;z=nz;move()
 }
 function reset(){dx=dy=0;z=1;move()}
 for(let [k,fn] of Object.entries({minus:()=>scale(.84),plus:()=>scale(1/.84),fit:reset,percent:reset}))field.querySelector('[data-tool='+k+']').onclick=fn;
 viewport.onwheel=e=>{
  if(e.ctrlKey&&e.deltaY===0)return;
  e.preventDefault();let b=viewport.getBoundingClientRect();scale(Math.exp(-Math.sign(e.deltaY)*.095),e.clientX-b.left,e.clientY-b.top)
 };
 function coords(){
  let [a,b]=[...contacts.values()];if(!a)return null;
  return !b?{...a,d:0}:{x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.hypot(a.x-b.x,a.y-b.y)}
 }
 viewport.onpointerdown=e=>{
  if(e.button!==0)return;
  if(!contacts.size){drag=false;swallow=false}
  contacts.set(e.pointerId,{x:e.clientX,y:e.clientY});base=coords()
 };
 viewport.ondragstart=e=>e.preventDefault();
 viewport.onpointermove=e=>{
  if(!contacts.has(e.pointerId))return;
  contacts.set(e.pointerId,{x:e.clientX,y:e.clientY});let pt=coords();
  if(!drag&&Math.hypot(pt.x-base.x,pt.y-base.y)<5&&contacts.size===1)return;
  drag=swallow=true;viewport.setPointerCapture(e.pointerId);viewport.classList.add('drag');
  dx+=pt.x-base.x;dy+=pt.y-base.y;
  if(base.d&&pt.d){let r=viewport.getBoundingClientRect();scale(pt.d/base.d,pt.x-r.left,pt.y-r.top)}
  else move();base=pt
 };
 function finish(e){contacts.delete(e.pointerId);base=coords();if(!base){drag=false;viewport.classList.remove('drag')}}
 viewport.onpointerup=viewport.onpointercancel=finish;
 window.addEventListener('pointerup',finish,ev);
 viewport.addEventListener('click',e=>{if(swallow&&e.detail){e.stopPropagation();e.preventDefault();swallow=false}}, {...ev,capture:true});
 move();
 return ()=>{abort.abort();clearHighlight()}
}
