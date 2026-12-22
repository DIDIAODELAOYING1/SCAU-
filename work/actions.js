const namesKey='scau-wushan.names.v1',personal=Object.create(null)
for(let d of places){d.orig=d.name;d.baseSearch=d.keywords}
function syncNames(parsed,save){
 if(!parsed||Array.isArray(parsed)||typeof parsed!=='object')throw Error('文件格式不正确')
 let n=0
 for(let d of places){
   const key=d.src?.sid||d.key
   if(Object.hasOwn(parsed,key)&&typeof parsed[key]==='string'){
     let t=parsed[key].trim().slice(0,36)
     if(t&&t!==d.orig)personal[key]=t;else delete personal[key];n++
   }
   d.name=personal[key]||d.orig;d.keywords=d.baseSearch+' '+d.name.toLowerCase().replaceAll(' ','')
   for(let id of ['from','to']){const opt=$(id).querySelector('[value="'+d.idx+'"]');if(opt)opt.textContent=d.name}
 }
 for(let t of tags)t.b.textContent=t.q.name
 if(save){try{localStorage.setItem(namesKey,JSON.stringify(personal))}catch{toast('当前浏览器禁用了本地存储，可从说明页导出备份。')}}
 if(sel)showInfo(sel)
 invalid();return n
}
try{const saved=localStorage.getItem(namesKey);if(saved)syncNames(JSON.parse(saved),false)}catch{}
function editName(d){
 if(tour&&!paused)$('pause').click()
 $('nickOriginal').textContent='资料原名为「'+d.orig+'」'
 $('nick').value=d.name;$('nickname').showModal();$('nick').select()
 const apply=s=>{syncNames({[d.src?.sid||d.key]:s},true);$('nickname').close()}
 $('nickSave').onclick=()=>apply($('nick').value)
 $('nickDefault').onclick=()=>apply('')
 $('nickCancel').onclick=()=>$('nickname').close()
 $('nick').onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing)apply($('nick').value)}
}
$('backup').onclick=()=>{
 let a=el('a','');a.href=URL.createObjectURL(new Blob([JSON.stringify(personal,null,2)],{type:'application/json'}));a.download='五山校园-个人地名.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)
}
$('restore').onclick=()=>$('namesFile').click()
$('namesFile').onchange=async e=>{
 let f=e.target.files[0];if(!f)return
 $('about').close();try{if(f.size>512000)throw Error()
 let n=syncNames(JSON.parse(await f.text()),true);toast(n?'已导入 '+n+' 条个人地名':'未找到匹配的地点。')}catch{toast('请选择从此沙盘导出的 JSON 备份。')}
 e.target.value=''
}
function clearSel(){sel=null;shared.picked.value=-5;$('info').hidden=true;closePhoto();highlightZone();invalid()}
// Local focus offsets measured from each mapped footprint, then camera azimuth, pitch and frame width.
const hallEntries={
 '400487945':[29,-6,8,85,11,46],
 '1005782929':[-26,31,12.5,-176,11,61],
 'taishan':[-47,1,4,77,19,143],
 'huashan':[-43,2,2,103,22,112],
 'liuyi':[32,4,2,-73,23,113],
 'qilin':[-34,0,2,77,24,137],
 '205491391':[22.4,-29,8.2,41,15,40],
 '205495147':[21,-14,7,63,13,44],
 '613936879':[3,-13,4,0,8,28]
}
function showInfo(d){
 let b=d.src
 let html='<div class="row"><span class="chip">'+esc(d.kind||b?.kind)+'</span><button id="editName" class="edit">改名</button><button title="关闭" id="closeInfo">'+icon('x')+'</button></div><h2>'+esc(d.name)+'</h2>'
 if(d.name!==d.orig)html+='<small>个人地名 · 原名 '+esc(d.orig)+'</small>'
 if(d.units&&d.section==='教学楼')html+='<small>'+esc(d.units.replaceAll('|',' · '))+'</small>'
 if(d.sport)html+='<small>'+esc(d.source)+'</small>'
 if(d.description)html+='<p>'+esc(d.description)+'</p>'
 if(b?.height_m&&!b.underground){
   html+='<div class="stat"><span><b>'+b.height_m+'</b> m 参考高度</span><span><b>'+Math.round(b.area_m2).toLocaleString()+'</b> ㎡ 轮廓</span></div>'
   html+='<small>'+esc(b.height_src)+' · '+esc(b.name_src)+'<br>'+esc(b.source)+(b.osm_id?' · '+esc(b.osm_id):' · 机器提取轮廓')+'</small>'
 }else if(b?.underground)html+='<p>五山站主体位于地下，地面仅示意 A 口。</p>'
 else if(d.key==='nonglin')html+='<small>校方公布尺寸 · 位置依据现场标注推定</small>'
 else if(b?.layer==='icons')html+='<small>独立建模 · 位置及尺寸为示意</small>'
 html+='<div class="actions"><button id="look">'+icon('up')+'俯视</button><button id="startAt">'+icon('route')+'从这出发</button></div>'
 if(d.key==='s4'||d.key==='zijing')html=html.replace(/<button id="startAt".*?<\/button>/,'<button id="connect">'+(d.key==='zijing'?'北侧高架':'紫荆桥')+'</button>')
 $('info').innerHTML=html;$('info').hidden=false;addCompare(d)
 if(plates.some(p=>p[1]===d.key)){
   let details=el('button','plateLink');details.textContent='看渲染图';details.onclick=()=>openAlbum(d.key)
   $('info').querySelector('.chip').after(details)
 }
 if(hallEntries[d.key]){
   const entry=el('button','');entry.id='entrance';entry.textContent=d.kind==='运动场'?'看台':'看入口'
   $('look').after(entry)
   entry.onclick=()=>{
     if(entry.getAttribute('aria-pressed')==='true'){focus(d);return}
     stopTour()
     const [dx,dy,dz,a,p,span]=hallEntries[d.key],w=fit(span),shift=W<700?0:w*.086
     move({x:d.x+dx-Math.cos(a*rad)*shift,y:d.y+dy-Math.sin(a*rad)*shift,z:d.z+dz-(W<700?w*.18:0),w,a,p})
     entry.setAttribute('aria-pressed','true');entry.textContent=d.kind==='运动场'?'看全场':'看全楼'
   }
 }
 $('editName').onclick=()=>editName(d)
 $('closeInfo').onclick=()=>{stopTour();clearSel()}
 $('look').onclick=()=>{stopTour();if($('entrance')){$('entrance').setAttribute('aria-pressed','false');$('entrance').textContent=d.kind==='运动场'?'看台':'看入口'}move({x:d.x,y:d.y,w:Math.max(V.w,160),a:0,p:89.98})}
 if($('connect'))$('connect').onclick=()=>choose(lookup.get(d.key==='zijing'?'s4':'zijing'))
 else $('startAt').onclick=()=>{openRoute();addStop(d)}
}
function focus(d,auto=false){
 if(!auto)stopTour()
 clearSel();sel=d;active=-1;highlightZone();shared.picked.value=d.num||-5
 if(d.num&&!meshes.buildings.visible){checkLayer('buildings',true)}
 if(['s4','zijing'].includes(d.key))checkLayer('viaduct',true)
 if(['bauhinia','canopy'].includes(d.key))checkLayer('trees',true)
 if(['317102401','360207032','qilinfield'].includes(d.key))checkLayer('garden',true)
 if(d.sport||d.kind==='运动场'||d.key==='northcourts'||d.src?.osm_id==='205495150')checkLayer('sports',true)
 if(d.key==='taishan')checkLayer('buildings',true)
 if(d.kind==='湖泊')checkLayer('water',true)
 const width={400487945:165,1005782929:161,1492101744:510,southgate:45,205489317:81,360207032:97,1492101746:116,solarterms:68,bauhinia:270}
 let a=d.azimuth||0,w=fit(width[d.key]||d.view_m||195),h=d.zmax?Math.max(d.zmax-d.z,1):0
 let delta=W<700?0:w*(d.key==='1492101744'?.079:d.key==='613936879'?.035:.064)
 let [dx,dy]=({taishan:[-8,0],huashan:[-3,-2],qilin:[6,0],400487945:[5,-3],1005782929:[-5,7],614119172:[0,-5],317102401:[2,-6],317102400:[-3,1],205495147:[4,-7],205491391:[12,-11],205495146:[-3,46],957193796:[9,-13],205485830:[-5,-13],205503549:[6,0],362332924:[0,-5],614119192:[7,-5],4540665445:[1,-8],1492101744:[-38,0],1492101746:[28,35]})[d.key]||[0,0]
 if(d.key==='1492101746')a=-157
 let z=d.z+h*.42+(d.key==='bauhinia'?9:d.key==='solarterms'?-3:d.key==='360207032'?-4:0)
 if(W<700){w*=d.key==='zijing'?.88:1.08;z-=w*.18}
 move({x:d.x+dx-Math.cos(a*rad)*delta,y:d.y+dy-Math.sin(a*rad)*delta,a,p:d.pitch??({southgate:10,1492101744:28,1492101746:17,zijing:25,s4:35,linfeng:28,lionfountain:32,solarterms:54,canopy:52,bauhinia:32,360207032:57})[d.key]??(d.num?(h>25?23:29):49),w,z},auto?1420:890)
 showInfo(d)
}
function choose(d){
 hideSearch();$('search').value=''
 if(routeState)addStop(d)
 else{closeAll();focus(d)}
}
let timer,step=0,travel=['southgate','1492101744','614119172','bauhinia','614119184','ningyin','linfeng','360701428','614119155','205503560','205489317','nonglin','lionfountain','solarterms','360207032','317102401','613936879','317102400','hongze','canopy','zijing','205495146','205495147','s4','205491391','957193796','4540665445','qilinfield']
function visit(idx){
 clearTimeout(timer);step=(idx+travel.length)%travel.length;let d=lookup.get(travel[step])
 $('tourname').textContent=String(step+1).padStart(2,'0')+' / '+travel.length+'　'+d.name
 focus(d,true);if(!paused)timer=setTimeout(()=>visit(step+1),8300)
}
function stopTour(){clearTimeout(timer);tour=false;$('tourbar').hidden=true;$('bottom').hidden=false}
$('play').onclick=()=>{closeAll();tour=true;paused=false;$('tourbar').hidden=false;$('bottom').hidden=true;$('pause').innerHTML=icon('pause');visit(0)}
$('prev').onclick=()=>visit(step-1);$('next').onclick=()=>visit(step+1)
$('pause').onclick=()=>{paused=!paused;$('pause').innerHTML=icon(paused?'play':'pause');clearTimeout(timer);if(!paused)timer=setTimeout(()=>visit(step+1),6400)}
$('stop').onclick=()=>zone(0)
const graph=[],nodes=[],xy=new Map()
function vertex(x,y,z){const key=x+','+y;if(xy.has(key))return xy.get(key);let i=graph.length;graph.push([]);nodes.push([x,y,z]);xy.set(key,i);return i}
for(let [x,y,z,a,b,c] of meta.paths){let u=vertex(x,y,z),v=vertex(a,b,c),cost=Math.hypot(x-a,y-b);graph[u].push([v,cost]);graph[v].push([u,cost])}
function snap(d){
 // Use the path in front of the stairs for these two buildings.
 const [px,py]=({'400487945':[56.57,251.27],'1005782929':[155.93,113.8]})[d.key]||[d.x,d.y]
 let r=1e10,o=0;nodes.forEach(([x,y],i)=>{let s=Math.hypot(x-px,y-py);if(s<r){r=s;o=i}});return [o,r]
}
function shortest(s,t){
 const n=nodes.length,dist=new Float64Array(n).fill(Infinity),prev=new Int32Array(n).fill(-1),candidates=new Set([s]);dist[s]=0
 while(candidates.size){
  let cur=-1,best=Infinity
  for(let u of candidates)if(dist[u]<best){best=dist[u];cur=u}
  if(cur===t)break
  candidates.delete(cur)
  for(let [v,c] of graph[cur])if(dist[v]>best+c){dist[v]=best+c;prev[v]=cur;candidates.add(v)}
 }
 const path=[];for(let u=t;u>=0;u=prev[u])path.unshift(nodes[u])
 return [dist[t],path]
}
let pathLines=new T.Group(),endpoints=[null,null],routeNames=['from','to']
scene.add(pathLines)
function removeLines(){for(let o of [...pathLines.children]){o.geometry.dispose();o.material.dispose();pathLines.remove(o)}}
function closeRoute(){routeState=false;$('route').hidden=true;$('measure').classList.remove('on');removeLines();invalid()}
function resetRoute(){
 endpoints=[null,null];measuring=0;removeLines()
 for(let k of routeNames){$(k).value='';$(k).querySelector('[value="pin"]')?.remove()}
 $('distance').textContent='';invalid()
}
function openRoute(){leavePilot();
 stopTour();clearSel();closeAll();routeState=true;resetRoute();$('route').hidden=false;$('measure').classList.add('on')
}
function pointLine(points,r,c,order){
 let line=new T.CurvePath()
 if(points.length===1||points.length>1&&points.every(p=>p.distanceTo(points[0])<.015))return
 for(let i=1;i<points.length;i++)if(points[i].distanceTo(points[i-1])>.001)line.add(new T.LineCurve3(points[i-1],points[i]))
 const o=new T.Mesh(new T.TubeGeometry(line,Math.max(points.length*2,8),r,6,false),new T.MeshBasicMaterial({color:c,depthTest:false,depthWrite:false,transparent:true,opacity:.96}));o.renderOrder=order;pathLines.add(o)
}
function endpointMarker(v,col,r){
 for(let [rad,c,k] of [[r*1.35,0xfffdf6,4],[r,col,5]]){
 let o=new T.Mesh(new T.SphereGeometry(rad,16,10),new T.MeshBasicMaterial({color:c,transparent:true,depthTest:false,depthWrite:false}));o.position.copy(v);o.renderOrder=k;pathLines.add(o)
 }
}
function routeUpdate(){
 removeLines();let [a,b]=endpoints;invalid()
 const setpoint=(q,c,r)=>{if(q)endpointMarker(vec(...nodes[snap(q)[0]]),c,r)}
 if(!a||!b){setpoint(a||b,a?0x087258:0xe86c2f,V.w*.006);$('distance').innerHTML='<p>请继续选择'+(a?'终点':'起点')+'。</p>';return}
 let [s,d1]=snap(a),[t,d2]=snap(b),[len,path]=shortest(s,t)
 const pts=path.map(p=>vec(...p)),bb=new T.Box3().setFromPoints(pts),center=bb.getCenter(vec()),size=bb.getSize(vec())
 const w=Math.max(215,size.x*1.5,size.y*1.48*W/H),r=clamp(w/460,1.05,9)
 pointLine(pts,r*1.7,0xfffcdf,2);pointLine(pts,r,0xc54b23,3)
 setpoint(a,0x087258,r*2.9);setpoint(b,0xe86c2f,r*2.9)
 const prefix=len>1000?(len/1000).toFixed(2)+' 公里':Math.round(len)+' 米'
 $('distance').innerHTML='<hr><strong>约 '+prefix+'</strong><small>沿路网步行约 '+Math.ceil(len/75)+' 分钟。起终点距所选位置约 '+Math.round(d1)+' 米和 '+Math.round(d2)+' 米，这两段未计入。线路含台阶，门禁及施工情况以现场为准。</small>'
 active=-1;highlightZone()
 move({x:center.x+(W>850?w*.1:0),y:center.y+(W<700?w*.42:0),w:W<700?w*1.26:w,p:68,a:0,z:center.z})
}
function addStop(q){
 if(q.key==='s4'||q.idx==null&&snap(q)[1]>85){toast('请在校内步道或紫荆桥上选点。');return}
 let k=measuring;if(endpoints[0]&&endpoints[1]){resetRoute();k=0}
 let target=$(routeNames[k]);if(q.idx==null){target.querySelector('[value="pin"]')?.remove();target.add(new Option(q.name,'pin'))}
 target.value=q.idx??'pin';endpoints[k]=q;measuring=1-k;routeUpdate()
}
routeNames.forEach((k,i)=>{
 const s=$(k);s.add(new Option(i?'选择终点':'选择起点',''))
 for(let d of places)if(d.key!=='s4')s.add(new Option(d.name,d.idx))
 s.onchange=()=>{if(s.value==='pin')return;endpoints[i]=s.value===''?null:places[Number(s.value)];measuring=endpoints[0]?1:0;routeUpdate()}
})
$('reverse').onclick=()=>{let [a,b]=endpoints;if(!a||!b)return;resetRoute();addStop(b);addStop(a)}
$('clear').onclick=resetRoute
$('measure').onclick=()=>routeState?closeRoute():openRoute()
function hideSearch(){$('results').hidden=true}
const featured=['614119172','nonglin','qilinfield','southgate','1492101744','317102401','317102400','205495147','613936879','205491391','4540665445','zijing','s4','canopy','bauhinia','linfeng','solarterms','lionfountain','360207032','614119155','205489317','614119184'].map(k=>lookup.get(k))
function showResults(){
 let val=$('search').value.trim().replaceAll(' ','').toLowerCase(),res=$('results')
 const rank=d=>d.name===val?5:d.units?.split('|').includes(val)?4:d.name.includes(val)?3:d.section?2:0
 let qs=val?places.filter(d=>d.keywords.includes(val)).sort((a,b)=>rank(b)-rank(a)):featured
 res.innerHTML='<p>'+(val?(qs.length?'找到 '+qs.length+' 处地点':'未找到，请试试楼号或简称'):'校园景点与建筑')+'</p>'
 for(let q of qs.slice(0,80)){
  let b=el('button','');b.innerHTML='<span>'+esc(q.name)+'</span><small>'+esc(q.kind)+'</small>';b.onclick=()=>choose(q);res.append(b)
 }
 res.hidden=false
}
$('search').oninput=showResults;$('search').onfocus=showResults;$('search').onclick=showResults
$('search').onkeydown=e=>{if(e.key==='Enter'){$('results').querySelector('button')?.click();$('search').blur()}}
function closeAll(){$('studio').hidden=true;hideSearch();$('layers').hidden=true;$('options').classList.remove('on');closeRoute()}
$('options').onclick=()=>{let show=$('layers').hidden;closeAll();$('layers').hidden=!show;$('options').classList.toggle('on',show)}
const names={buildings:'建筑与地标',trees:'乔木与花林',water:'湖泊与泳池',road:'道路与步道',sports:'运动场地',garden:'草地与广场',viaduct:'快速路与紫荆桥',city:'周边建筑',street:'周边街道',labels:'地名标注'}
function checkLayer(k,on){
 if(k==='labels')labels=on
 else{
 meshes[k].visible=on;shadeDirty=true
 shared.showAO.value=meshes.trees.visible&&meshes.buildings.visible?1:0
 }
 $('layer_'+k).checked=on;invalid()
}
for(let [k,n] of Object.entries(names)){
 let label=el('label','');label.innerHTML=n+'<input id="layer_'+k+'" type="checkbox" checked>';label.lastElementChild.onchange=e=>checkLayer(k,e.target.checked);$('checks').append(label)
}
$('heat').onchange=e=>{shared.heat.value=e.target.checked?1:0;$('legend').hidden=!e.target.checked;invalid()}
$('time').onclick=()=>{night=!night;shared.night.value=night?1:0;document.body.classList.toggle('dusk',night);$('time').innerHTML=icon(night?'sun':'moon');invalid()}
$('help').onclick=()=>$('about').showModal()
document.querySelectorAll('[data-close]').forEach(b=>b.onclick=()=>b.dataset.close==='about'?$('about').close():closeAll())
document.addEventListener('pointerdown',e=>{if(!e.target.closest('#find'))hideSearch()})
function manual(){leavePilot();flying=null;active=-1;highlightZone();if(tour&&!paused)$('pause').click()}
$('home').onclick=()=>zone(0)
$('north').onclick=()=>{const w=active===0?fit(4900):V.w;manual();move({a:0,w},450)}
$('up').onclick=()=>{const w=active===0?Math.max(fit(4900),W/H*3060):V.w;manual();move({a:0,w,p:V.p>82?47:89.98},530)}
function zoom(f){manual();move({w:clamp(V.w*f,16,6600)},290)}
$('plus').onclick=()=>zoom(.68);$('minus').onclick=()=>zoom(1.48)
$('minimap').onclick=e=>{let r=$('minimap').firstElementChild.getBoundingClientRect();manual();move({x:(2*(e.clientX-r.left)-153)/.092,y:(78-2*(e.clientY-r.top))/.092,z:5})}
function screenRay(x,y){ray.setFromCamera(new T.Vector2(x/W*2-1,1-y/H*2),cam);return ray}
function hit(x,y,groundOnly=false){
 let list=groundOnly?[meshes.ground]:all.filter(m=>m.visible&&m.name!=='trees')
 return screenRay(x,y).intersectObjects(list.flatMap(o=>o.isGroup?o.children.filter(m=>m.visible):o),false)[0]
}
function click(x,y){
 let e=hit(x,y);if(!e)return
 if(e.object.parent===meshes.buildings){
  let id=e.object.geometry.getAttribute('datum').getX(e.faceIndex*3)
  choose(groups[id-1].place)
 }else if(e.object===meshes.sports){
    const id=e.object.geometry.getAttribute('datum').getX(e.faceIndex*3)
    let q=lookup.get(groups[id-1]?.key)
    if(!q){
      let closest=Infinity
      for(const p of meta.courts){
        const dist=Math.hypot(e.point.x-p.x,e.point.y-p.y)
        if(dist<closest&&dist<p.view_m*.4){closest=dist;q=p}
      }
      if(!q)q=marks.find(p=>p.kind==='运动场'&&Math.hypot(e.point.x-p.x,e.point.y-p.y)<103)
    }
    if(q)choose(q);else if(routeState)addStop({x:e.point.x,y:e.point.y,z:e.point.z,name:'场边选点'})
 }else if(e.object===meshes.garden&&e.object.geometry.getAttribute('datum').getX(e.faceIndex*3)>0)choose(lookup.get('qilinfield'))
 else if(e.object===meshes.viaduct&&e.point.x>311&&e.point.x<572&&Math.abs(e.point.y+587)<14&&e.point.z>22)choose(lookup.get('zijing'))
 else if(e.object===meshes.viaduct&&routeState)toast('快速路不在校内步行路网内，请选择校园道路。')
 else if(e.object===meshes.viaduct&&Math.hypot(e.point.x-560,e.point.y-73)<245)choose(lookup.get('s4'))
 else if(routeState)addStop({x:e.point.x,y:e.point.y,z:e.point.z,name:'地图选点'})
 else if(sel){clearSel();stopTour()}
}
let pointers=new Map(),drag=null,pinch=null,stamp=0
C.oncontextmenu=e=>e.preventDefault()
C.onpointerdown=e=>{C.setPointerCapture(e.pointerId);pointers.set(e.pointerId,[e.clientX,e.clientY]);drag={x:e.clientX,y:e.clientY,startX:e.clientX,startY:e.clientY,pan:e.button!==0||e.shiftKey,far:pointers.size>1||e.button!==0};pinch=null;if(!$('layers').hidden)closeAll()}
function pan(x,y){
 let s=V.w/W,a=V.a*rad,r=y*s/Math.max(.27,Math.sin(V.p*rad))
 V.x+=-x*s*Math.cos(a)-r*Math.sin(a);V.y+=-x*s*Math.sin(a)+r*Math.cos(a)
 V.x=clamp(V.x,-2010,2010);V.y=clamp(V.y,-1200,1200)
}
function endShift(){clearTimeout(stamp);stamp=setTimeout(()=>{if(V.w<700&&!flying&&!drag){const g=hit(W*.5,H*.5,true);if(g&&Math.abs(V.z-g.point.z)>2&&g.point.z>-25){V.z=g.point.z;V.x=g.point.x;V.y=g.point.y}}shadeDirty=true;invalid()},130)}
C.onpointermove=e=>{
 if(!drag||!pointers.has(e.pointerId))return
 let dx=e.clientX-drag.x,dy=e.clientY-drag.y
 pointers.set(e.pointerId,[e.clientX,e.clientY])
 if(Math.hypot(e.clientX-drag.startX,e.clientY-drag.startY)>4)drag.far=true
 if(!drag.far)return
 if(pilot){pilot.yaw+=dx*.004;pilot.pitch=clamp(pilot.pitch-dy*.004,-1.45,1.45);drag.x=e.clientX;drag.y=e.clientY;invalid();return}
 manual()
 if(pointers.size===2){
   let [[x,y],[a,b]]=[...pointers.values()],r=Math.hypot(x-a,y-b),u=(x+a)/2,v=(y+b)/2
   if(pinch&&r>1){V.w=clamp(V.w*pinch.r/r,16,6600);pan(u-pinch.u,v-pinch.v)}
   pinch={u,v,r}
 }else if(drag.pan)pan(dx,dy)
 else{V.a-=dx*.31;V.p=clamp(V.p+dy*.24,photoActive?-37:Math.min(13,V.p),89.98)}
 drag.x=e.clientX;drag.y=e.clientY;endShift();invalid()
}
C.onpointerup=e=>{if(!intro&&!pilot&&!photoActive&&drag&&!drag.far&&e.button===0)click(e.clientX,e.clientY);pointers.delete(e.pointerId);drag=null;pinch=null}
C.onpointercancel=()=>{drag=null;pointers.clear()}
C.ondblclick=e=>{if(pilot||routeState||sel)return;let h=hit(e.clientX,e.clientY,true);if(h){manual();move({x:h.point.x,y:h.point.y,z:h.point.z,w:Math.max(40,V.w*.55)},420)}}
C.onwheel=e=>{
 e.preventDefault();if(pilot)return;manual()
 const plane=new T.Plane(vec(0,0,1),-V.z),pt=hit(e.clientX,e.clientY,true)?.point||screenRay(e.clientX,e.clientY).ray.intersectPlane(plane,vec())
 let w=clamp(V.w*Math.exp(clamp(e.deltaY*(e.deltaMode===1?.035:.00135),-.5,.5)),16,6600)
 if(pt){V.x=clamp(V.x+(pt.x-V.x)*(1-w/V.w),-2010,2010);V.y=clamp(V.y+(pt.y-V.y)*(1-w/V.w),-1200,1200);if(w<V.w&&pt.z>-25)V.z+=(pt.z-V.z)*(1-w/V.w)}
 V.w=w;invalid();endShift()
}
window.addEventListener('keydown',e=>{
 if($('album').open||$('schools').open||$('groundsDialog').open)return
 if(e.key==='Escape'){if(dismissStudio())return;if($('nickname').open){$('nickname').close();return}if($('about').open){$('about').close();return}closeAll();stopTour();clearSel();$('search').blur();return}
 if(e.target.matches('input,select'))return
 if(e.key==='/'){e.preventDefault();$('search').focus()}
 if(e.key==='='||e.key==='+')zoom(.7)
 if(e.key==='-')zoom(1.4)
 if(e.key==='Home')zone(0)
})
$('shot').onclick=()=>{
 let p=el('canvas',''),ctx=p.getContext('2d');highRes();p.width=C.width;p.height=C.height
 ctx.fillStyle=night?'#233c4d':'#f0f3e9';ctx.fillRect(0,0,p.width,p.height);ctx.drawImage(C,0,0);restoreRes()
 ctx.fillStyle=night?'#f2f6e9':'#234639';ctx.font=Math.max(11,p.width/100)+'px Microsoft YaHei';ctx.fillText('华南农业大学 · 五山校区　|　© OpenStreetMap contributors · Overture Maps Foundation',18,p.height-19)
 p.toBlob(blob=>{let a=el('a','');a.href=URL.createObjectURL(blob);a.download='五山校园-'+(sel?.name||'鸟瞰')+'.png';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)})
}
const schoolDialog=$('schools')
function pinpoint(place){
 schoolDialog.close();closeAll();choose(place)
}
const lessonList=marks.filter(q=>q.section==='教学楼')
for (let [j,q] of lessonList.entries()){
 let b=el('button','')
 b.title=q.name
 if(pictures[j+22]){
    let pic=el('img','');pic.loading='lazy';pic.alt='';pic.src='data:image/jpeg;base64,'+pictures[j+22];b.append(pic)
 }
 b.append('教'+'一二三四五六'[j]);b.onclick=()=>pinpoint(q);$('teaching').append(b)
}
let units=marks.flatMap(q=>q.units?q.units.split('|').map(s=>[q,s]):[])
for(let [j,[q,title]] of units.entries()){
 let b=el('button',''); b.title=q.name
 b.innerHTML='<small>'+String(j+1).padStart(2,'0')+'</small>'+esc(title)
 b.onclick=()=>pinpoint(q);$('colleges').append(b)
}
$('departments').onclick=()=>{
 if(tour&&!paused)$('pause').click()
 closeAll();schoolDialog.showModal();schoolDialog.scrollTop=0
}
$('closeSchools').onclick=()=>schoolDialog.close()
for(let b of document.querySelectorAll('[data-site]'))b.onclick=()=>pinpoint(lookup.get(b.dataset.site))
const groundDialog=$('groundsDialog')
function openCourt(q){groundDialog.close();choose(q)}
for (const [key,pic] of [['taishan',47],['huashan',48],['liuyi',49],['qilin',50]]){
 const q=lookup.get(key),btn=el('button',''),img=el('img',''),name=el('span','')
 img.alt='';img.loading='lazy';img.src='data:image/jpeg;base64,'+pictures[pic]
 name.textContent=q.name;btn.append(img,name);btn.onclick=()=>openCourt(q);btn.dataset.ground=key;$('stadiums').append(btn)
}
function listCourts(sport){
 for(const btn of $('sportTabs').children)btn.setAttribute('aria-pressed',String(btn.dataset.sport===sport))
 const list=$('courtList');list.replaceChildren()
 const rows=new Map()
 for(const q of meta.courts.filter(v=>v.sport===sport)){
  if(!rows.has(q.zone)){
    const section=el('section',''),name=el('b','');name.textContent=q.zone
    section.append(name);rows.set(q.zone,section);list.append(section)
  }
  const line=rows.get(q.zone),b=el('button','')
  b.textContent=q.orig.includes('半场')?'半场':q.orig.split(' ').at(-1)+' 号'
  b.title=q.name;b.setAttribute('aria-label',q.name);b.dataset.court=q.key;b.onclick=()=>openCourt(q);line.append(b)
 }
}
for(const sport of ['basketball','tennis','volleyball','badminton','pickleball']){
 const qs=meta.courts.filter(q=>q.sport===sport),b=el('button','')
 if(!qs.length)continue
 b.dataset.sport=sport;b.textContent=qs[0].kind.replace(/场$/,'')+' '+qs.length;b.onclick=()=>listCourts(sport);$('sportTabs').append(b)
}
$('courtTotal').textContent=meta.courts.length+' 片球场'
listCourts('basketball')
$('grounds').onclick=()=>{
 if(tour&&!paused)$('pause').click()
 closeAll();groundDialog.showModal();groundDialog.scrollTop=0
}
$('closeGrounds').onclick=()=>groundDialog.close()
function visitLink(){
 let key=decodeURIComponent(location.hash.slice(1)),target=lookup.get(key)||marks.find(d=>d.name===key)
 if(target)choose(target)
 else if(key==='sports')$('grounds').click()
 else if(key==='schools')$('departments').click()
}
window.addEventListener('hashchange',visitLink)
bootStudio();if(location.hash)visitLink()
$('loading').hidden=true;requestAnimationFrame(frame)
window.campus={twin,places,meta,focus,choose,zone,rd,routeUpdate,setTime:()=>$('time').click(),get view(){return V},get selected(){return sel},get flying(){return !!flying}}
}
function fallback(e){
 console.error(e)
 document.body.className='no3d'
 const msg=$('loading')
 msg.hidden=false;msg.innerHTML='<h2>华南农业大学 · 五山校区</h2><p>当前窗口未能启动三维渲染。可用新版 Edge 或 Chrome 打开，或先浏览下方的校园影像。</p><p><a href="compare.html">看校园对比图</a>　<a href="media/Digital-SCAU-720p.mp4">播放航拍</a>　<a href="?lite">低画质重试</a></p><small></small>'
 msg.querySelector('small').textContent=e.message||'请检查浏览器是否启用了 WebGL 2。'
 if(window.localCompare){
  msg.querySelector('a').href=window.localCompare
  msg.querySelectorAll('a')[1].hidden=true
 }
}
C.addEventListener('webglcontextlost',()=>fallback(new Error('图形设备连接已中断，请关闭其他大型三维窗口后重试。')))
launch().catch(fallback)
