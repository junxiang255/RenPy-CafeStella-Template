'use strict';
const $=id=>document.getElementById(id),make=(t,c='')=>{let e=document.createElement(t);e.className=c;return e};
let meta,doc,L=[],idx=0,start=0,undo=[],redo=[],group='',busy=false,who={},bg={},dress={},actors={},pos={center:'居中',cafe_left:'偏左',cafe_right:'偏右',left:'左侧',right:'右侧'},trans={'':'无',dissolve:'溶解',fade:'淡入淡出',hpunch:'横向震动',vpunch:'纵向震动'};
const types={say:'对白',scene:'背景',show:'立绘',hide:'退场',menu:'分支',option:'选项',label:'章节',jump:'跳转',call:'调用',pause:'等待',raw:'源码',with:'转场',return:'返回',pass:'占位'};
const enc=s=>JSON.stringify(s),dec=s=>{try{return JSON.parse(s)}catch{return s.slice(1,-1)}},text=()=>L.join('\n'),dirty=()=>text()!==doc?.text,space=i=>L[i]?.match(/^\s*/)[0]||'';
function parse(s){
 let t=s.trim(),m,r={type:'raw',desc:t},f=(type,desc,extra={})=>({type,desc,...extra});
 if((m=t.match(/^label (\w+):$/)))return f('label',m[1]);
 if((m=t.match(/^(jump|call) (\w+)$/)))return f(m[1],m[2]);
 if(t==='menu:')return f('menu','选择路线');
 if((m=t.match(/^("(?:[^"\\]|\\.)*"):$/)))return f('option',dec(m[1]));
 if((m=t.match(/^(?:(\w+|"(?:[^"\\]|\\.)*")\s+)?("(?:[^"\\]|\\.)*")$/)))return f('say',dec(m[2]),{speaker:m[1]||''});
 if((m=t.match(/^scene (bg \w+|qiu sky)(?: with (\w+))?$/)))return f('scene',bg[m[1]]||m[1],{id:m[1],tr:m[2]||''});
 if((m=t.match(/^show (\w+)((?: (?!at |with )\w+){0,2})(?: at (\w+))?(?: with (\w+))?$/))&&actors[m[1]]){
 let a=m[1],ds=dress[a],parts=m[2].trim().split(' '),outfit=parts.find(x=>ds[x])||Object.keys(ds)[0],face=parts.find(x=>faces(a)[x])||'normal';
 return f('show',actors[a]+' · '+(ds[outfit]||''),{a,outfit,face,at:m[3]||'',tr:m[4]||''})
 }
 if((m=t.match(/^hide (\w+)(?: with (\w+))?$/))&&actors[m[1]])return f('hide',actors[m[1]],{a:m[1],tr:m[2]||''});
 if((m=t.match(/^(with|pause) ([\w.]+)$/)))return f(m[1],m[2]);
 if(['return','pass'].includes(t))return f(t,t);
 return r
}
function faces(a){let v=meta.cast.find(c=>c[0]===a)?.[2]||'happy';return {normal:'普通',smile:'微笑',[v]:({happy:'开心',talk:'说话',surprised:'惊讶'})[v]}}
function options(el,map,k){el.replaceChildren();for(let [v,title] of Object.entries(map))el.add(new Option(title,v));if(!Object.hasOwn(map,k))el.add(new Option(k,k));el.value=k}
function error(e){$('message').textContent=e.message||e;$('error').showModal()}
$('close').onclick=()=>$('error').close();
async function json(url,opt){let res=await fetch(url,opt),o=await res.json();if(!res.ok)throw Error(o.error||res.status);return o}
async function init(){
 meta=await json('meta');
 who={'':'旁白','"我"':'我'};
 actors={};if(meta.fox){actors.wuxue=who.qiu_w='秋月雾雪';dress.wuxue={base:'巫女服'}}
 meta.cast.forEach(([a,ds],i)=>{let c=meta.people[i];actors[a]=who[a]=c.name;dress[a]=Object.fromEntries(ds.map((k,j)=>[k,c.outfits[j][0]]))});
 who.centered='居中字幕';
 if(meta.sky)bg['qiu sky']='樱花树下';
 Object.entries(meta.bgs).forEach(([id,code])=>bg['bg '+id]=code==='00'?'花瓣':(['','咖啡馆','店门','车站','神社','校园','公园'][+code[0]]||id)+' · '+({day:'白天',sunset:'黄昏',night:'夜晚',closed:'打烊'}[id.split('_').pop()]||id));
 options($('file'),Object.fromEntries(meta.files.map(x=>[x,x])),meta.files[0]);await openFile(meta.files[0])
}
async function openFile(name){
 if(doc&&dirty()&&!confirm('切换将丢弃未保存的修改，继续吗？')){$('file').value=doc.name;return}
 doc=await json(name);L=doc.text.split('\n');start=Math.max(0,L.findIndex(s=>/^label /.test(s)));undo=[];redo=[];$('find').value='';$('status').textContent='已载入 game / '+name;
 let first=L.findIndex(s=>s.includes('这里是雾雪'));if(first<0)first=L.findIndex((s,i)=>i>=start&&parse(s).type==='say');selectLine(first<0?start:first)
}
$('file').onchange=e=>openFile(e.target.value).catch(error);
function list(scroll=false){
 const box=$('list'),old=box.scrollTop,q=$('find').value.trim().toLowerCase();box.replaceChildren();let n=0,labels={},current='';
 L.forEach((s,i)=>{
 if(i<start||!s.trim())return;
 let d=parse(s),k=d.type==='say'?(who[d.speaker]||(d.speaker.startsWith('"')?dec(d.speaker):d.speaker)):types[d.type];
 if(d.type==='label'){labels[i]=d.desc;if(i<=idx)current=String(i)}
 if(!(s+' '+d.desc+' '+k).toLowerCase().includes(q))return;
 let b=make('button','row '+(i===idx?'active ':'')+(d.type==='label'?'title':d.type==='say'?'':['option','menu','jump','call'].includes(d.type)?'branch':'cmd'));
 for(let [tag,t] of [['em',i+1],['b',k],['span',d.desc]]){let a=make(tag);a.textContent=t;b.append(a)}
 b.style.paddingLeft=8+Math.max(0,space(i).length-4)*1.8+'px';b.title=s.trim();b.onclick=()=>selectLine(i);box.append(b);n++
 });
 $('count').textContent=n+' 行';options($('jump'),labels,current);
 box.scrollTop=old;if(scroll)box.querySelector('.active')?.scrollIntoView({block:'nearest'})
}
$('find').oninput=()=>list();$('jump').onchange=e=>{$('find').value='';selectLine(+e.target.value)};
function selectLine(i){idx=Math.max(start,Math.min(i,L.length-1));group='';refresh(true)}
function state(){return {L:L.slice(),idx}}
function before(key=''){if(!key||key!==group){undo.push(state());if(undo.length>160)undo.shift()}group=key;redo=[]}
function historyStep(src,dst){if(!src.length||busy)return;dst.push(state());let s=src.pop();L=s.L;selectLine(s.idx)}
$('undo').onclick=()=>historyStep(undo,redo);$('redo').onclick=()=>historyStep(redo,undo);
function update(){ $('dirty').textContent=dirty()?'● 未保存':'已同步';$('undo').disabled=!undo.length;$('redo').disabled=!redo.length;$('pos').textContent='第 '+(idx+1)+' 行  /  '+L.length;$('lineId').textContent='L'+(idx+1)}
function refresh(scroll=false){list(scroll);preview();fields();$('raw').value=L[idx];update()}
function change(s,key='',redraw=true){
 if(s===L[idx])return;
 before(key);L[idx]=s;list();preview();update();
 if(key!=='raw')$('raw').value=s;if(redraw)fields()
}
$('raw').oninput=e=>{let s=e.target.value.replace(/\r?\n/g,' ');if(s!==e.target.value)e.target.value=s;change(s,'raw')};
function preview(){
 let bgid='',people={},last=null,paths=[];
 for(let i=start;i<=idx;i++){
 if(!L[i].trim())continue;
 let d=parse(L[i]),depth=space(i).length;
 while(paths.length&&depth<=paths.at(-1).depth)paths.pop();
 if(d.type==='option'||/^if |^elif |^else:/.test(L[i].trim())){
 let end=blockEnd(i);
 if(end<=idx){i=end-1;continue}
 paths.push({depth})
 }
 if(d.type==='scene'){bgid=d.id;people={};last=null}
 if(d.type==='show'){if(!d.at)d.at=people[d.a]?.at||'center';people[d.a]=d;last=null}
 if(d.type==='hide'){delete people[d.a];last=null}
 if(d.type==='say')last=d;
 if(d.type==='label'){last=null;people={};bgid=''}
 if(d.type==='option'||d.type==='menu')last={speaker:'centered',desc:d.desc}
 }
 $('place').textContent=bg[bgid]||'无背景';
 let key=JSON.stringify([bgid,people]);let layers=$('layers');
 if(layers.dataset.key!==key){
 layers.dataset.key=key;layers.replaceChildren();
 if(bgid){let img=make('img');img.src=bgid==='qiu sky'?'qiu/sky.webp':'stella_stand/bg'+meta.bgs[bgid.slice(3)]+'.png';layers.append(img)}
 for(let d of Object.values(people))sprite(d)
 }
 let say=$('say');say.replaceChildren();say.className=last?.speaker==='centered'?'center':'';
 if(last){if(last.speaker&&!say.className){let b=make('b');b.textContent='【 '+(who[last.speaker]||dec(last.speaker))+' 】';say.append(b)}say.append(document.createTextNode(last.desc))}
}
function sprite(d){
 const box=make('div','person'),pct=x=>x+'%';let w,h,zoom,seq,ox=0,oy=0;
 if(d.a==='wuxue'){w=1024;h=1536;zoom=1.25;seq=[['qiu/wuxue.png',0,0,w,h]]}
 else{
 let i=meta.cast.findIndex(c=>c[0]===d.a),c=meta.people[i],j=Math.max(0,meta.cast[i][1].indexOf(d.outfit)),[v,b]=c.outfits[j][1][0],V=c.v[v],layers=V.layers,face=V.faces[Object.keys(faces(d.a)).indexOf(d.face)]||V.faces[0];
 [,ox,oy,w,h]=layers[b[0]];zoom=i===8?.86:.95;
 seq=[b[0],...face,...b.slice(1)].map(k=>['stella_stand/'+layers[k][0],...layers[k].slice(1)])
 }
 let x=({qiu_center:50,qiu_right:70,cafe_left:33,cafe_right:72,left:w*zoom/38.4,right:100-w*zoom/38.4})[d.at]??50;
 Object.assign(box.style,{width:pct(w*zoom/19.2),height:pct(h*zoom/10.8),top:pct(d.a==='wuxue'?1.67:(1080-Math.min(h*zoom,1020))/10.8),left:pct(x),transform:'translateX(-50%)'});
 for(let [path,l,t,bw,bh] of seq){let e=make('img');e.src=path;Object.assign(e.style,{left:pct((l-ox)*100/w),top:pct((t-oy)*100/h),width:pct(100*bw/w),height:pct(100*bh/h)});box.append(e)}
 $('layers').append(box)
}
function blockEnd(i){let j=i+1;while(j<L.length&&(!L[j].trim()||space(j).length>space(i).length))j++;return j}
function field(title,k,v,map,cb){
 let label=make('label'),e=make(map?'select':k==='words'?'textarea':'input');label.textContent=title;e.id=k;
 if(map)options(e,map,v);else e.value=v;
 e[map?'onchange':'oninput']=()=>cb(e.value);label.append(e);$('fields').append(label);return e
}
function action(parent,title,fn,cls=''){let b=make('button',cls);b.textContent=title;b.onclick=fn;$(parent).append(b)}
function labels(){return Object.fromEntries(L.filter(s=>/^label \w+:/.test(s)).map(s=>[parse(s).desc,parse(s).desc]))}
function fields(){
 let d=parse(L[idx]),t=d.type,p=space(idx),write=(s,k)=>change(p+s,k,!k),a=d.a;
 $('fields').replaceChildren();$('kind').textContent=types[t];
 if(t==='say'){
 let custom=!Object.hasOwn(who,d.speaker),say=(name,msg,key)=>write((name?name+' ':'')+enc(msg),key);
 field('发言人','speaker',custom?'custom':d.speaker,{...who,custom:'自定义姓名…'},v=>say(v==='custom'?enc('新角色'):v,d.desc));
 if(custom)field('角色名','custom',dec(d.speaker),null,v=>{d.speaker=enc(v);say(d.speaker,d.desc,'custom')});
 field('对白内容','words',d.desc,null,v=>{d.desc=v;say(d.speaker,v,'words')});
 action('fields','＋ 续写一句',()=>add('say'),'accent');
 }else if(['show','scene','hide'].includes(t)){
 let render=()=>write(t+' '+(t==='scene'?d.id:d.a)+(t==='show'?((d.a==='wuxue'?'':' '+d.outfit+' '+d.face)+(d.at?' at '+d.at:'')):'')+(d.tr?' with '+d.tr:''));
 let prop=(title,k,map)=>field(title,k,d[k],map,v=>{d[k]=v;render()});
 if(t==='scene')prop('场景','id',bg);
 else field('角色','actor',a,actors,v=>{d.a=v;d.outfit=Object.keys(dress[v])[0];d.face='normal';d.at=v==='wuxue'?'qiu_center':'center';render()});
 if(t==='show'){
 if(a!=='wuxue'){prop('服装','outfit',dress[a]);prop('表情','face',faces(a))}
 prop('位置','at',a==='wuxue'?{'':'沿用站位',qiu_center:'居中',qiu_right:'偏右',cafe_left:'偏左'}:{'':'沿用站位',...pos})
 }
 prop('过渡','tr',trans);
 }else if(t==='option'||t==='label'){
 field(t==='option'?'选项文字':'章节标识（修改后请检查跳转）','caption',d.desc,null,v=>write((t==='option'?enc(v):'label '+v)+':','caption'));
 if(t==='option')action('fields','＋ 添加同级选项',()=>insert(blockEnd(idx),[p+'"新选项":',p+'    "新剧情"']))
 }else if(t==='jump'||t==='call'){
 field('目标章节','target',d.desc,labels(),v=>write(t+' '+v));action('fields','定位到目标',()=>{let i=L.indexOf('label '+d.desc+':');if(i>=0)selectLine(i)})
 }else if(t==='menu'){
 let end=blockEnd(idx);for(let i=idx+1;i<end;i++)if(parse(L[i]).type==='option'&&space(i).length===p.length+4)action('fields','↳ '+parse(L[i]).desc,()=>selectLine(i));
 action('fields','＋ 添加选项',()=>insert(end,[p+'    "新选项":',p+'        "新剧情"']))
 }else if(t==='pause')field('秒数','sec',d.desc,null,v=>write('pause '+v,'sec'));
 else if(t==='with')field('过渡','effect',d.desc,trans,v=>write('with '+v));
 else $('fields').textContent='此指令保留原始写法，可在舞台下方编辑源码。';
 if(t==='option'||t==='menu'){
   action('fields',t==='option'?'删除此选项及其内容':'删除整个分支',()=>{
     if(confirm('连同内部剧情一起删除？可用撤销恢复。')){
       before();L.splice(idx,blockEnd(idx)-idx);selectLine(Math.min(idx,L.length-1))
     }
   })
 }
 let block=L[idx].trim().endsWith(':');
 for(let id of ['up','down','copy','delete'])$(id).disabled=block||idx<=start;
}
function insert(i,lines){before();L.splice(i,0,...lines);$('find').value='';selectLine(i)}
function add(t){
 let d=parse(L[idx]),p=space(idx),at=idx+1;
 if(d.type==='menu'){at=blockEnd(idx)}
 else if(L[idx].trim().endsWith(':'))p+='    ';
 let person=d.type==='say'&&d.speaker!=='centered'?d.speaker:(meta.fox?'qiu_w':'kanna');
 let s={say:(person?person+' ':'')+'"新台词"',scene:'scene bg cafe_day with dissolve',show:'show kanna cafe smile at center with dissolve',hide:'hide kanna',menu:'menu:',jump:'jump '+Object.keys(labels())[0],pause:'pause 0.5',raw:'pass'}[t];
 if(t==='label'){let n=1;while(labels()['chapter_'+n])n++;insert(L.length-1+(L.at(-1)?1:0),['label chapter_'+n+':','    "新章节"','    return','']);return}
 insert(at,t==='menu'?[p+s,p+'    "选项一":',p+'        "第一条路线"',p+'    "选项二":',p+'        "第二条路线"']:[p+s]);
 if(t==='say')$('words').select()
}
for(let t of ['say','scene','show','hide','menu','jump','pause','label','raw'])action('tools','＋ '+types[t],()=>add(t));
function move(n){let j=idx+n;if(!L[j]||space(j)!==space(idx)||L[j].trim().endsWith(':'))return;before();[L[j],L[idx]]=[L[idx],L[j]];selectLine(j)}
$('up').onclick=()=>move(-1);$('down').onclick=()=>move(1);
$('copy').onclick=()=>insert(idx+1,[L[idx]]);$('delete').onclick=()=>{before();L.splice(idx,1);selectLine(Math.min(idx,L.length-1))};
function step(n,onlySay){for(let i=idx+n;i>=start&&i<L.length;i+=n)if(L[i].trim()&&(!onlySay||['say','option'].includes(parse(L[i]).type))){selectLine(i);break}}
$('prev').onclick=()=>step(-1,true);$('next').onclick=()=>step(1,true);
async function write(op){
 if(busy)return;busy=true;group='';$('status').textContent='正在副本中执行 Ren’Py Lint…';document.querySelector('main').inert=true;document.querySelector('header').inert=true;
 try{let x=await json('write',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:doc.name,sha:doc.sha,text:text(),op})});
 if(op==='save'){doc.sha=x.sha;doc.text=text()}$('status').textContent=x.msg;update()}
 catch(e){$('status').textContent='操作失败，原文件未修改';error(e)}
 finally{busy=false;document.querySelector('main').inert=false;document.querySelector('header').inert=false}
}
$('save').onclick=()=>write('save');$('lint').onclick=()=>write('check');
$('export').onclick=()=>{let a=make('a');a.download=doc.name;a.href=URL.createObjectURL(new Blob([text()],{type:'text/plain;charset=utf-8'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)};
window.onbeforeunload=e=>{if(doc&&dirty()){e.preventDefault();e.returnValue=''}};
window.onkeydown=e=>{
 if(!doc||busy||e.isComposing||$('error').open)return;
 if(e.ctrlKey){let task={s:()=>write('save'),z:()=>$('undo').click(),y:()=>$('redo').click(),enter:()=>add('say')}[e.key.toLowerCase()];if(task){e.preventDefault();task()}}
 else if(!e.target.matches('textarea,input,select')&&['ArrowUp','ArrowDown'].includes(e.key)){e.preventDefault();step(e.key==='ArrowUp'?-1:1)}
};
init().catch(error)
