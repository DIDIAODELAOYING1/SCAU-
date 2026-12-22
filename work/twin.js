// All coordinates in metres in the original, Z-up reference frame.
const photoData=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob('__CAMDATA__'),c=>c.charCodeAt(0))))
const track=JSON.parse(atob('__TRAJECTORY__'))
const lightModes=[
 ['清晨',.87,-.36,.48,.29,0,.00078,.95,.10],['晴天',-.57,-.79,1.3,.025,0,.00053,1,0],
 ['午后',-.84,-.4,.73,.21,0,.00041,.97,0],['黄昏',-.86,.1,.28,.86,0,.00069,.83,.27],
 ['蓝调时刻',-.71,.24,.27,.04,0,.00072,.86,.60],['夜晚',-.63,-.56,.92,0,0,.00036,.85,1],
 ['雨后',.34,-.72,.95,.02,1,.00085,.97,.06]]
function lightMode(i){
 const [label,x,y,z,warm,wet,mist,exposure,dark]=lightModes[i]
 sun.set(x,y,z).normalize()
 environment(warm,wet,dark)
 for(const [k,v] of Object.entries({warm,wet,mist,exposure,night:dark}))shared[k].value=v
 $('weather').selectedIndex=i;night=dark>.42;document.body.classList.toggle('dusk',night);$('time').innerHTML=icon(night?'sun':'moon');shadeDirty=dirty=true
}
const shorePatches=JSON.parse(atob('__SHORE__')).map(([x,y,z,w])=>{
 const geo=JSON.parse(w);return [x,y,z,geo.type==='Polygon'?[geo.coordinates[0]]:geo.coordinates.map(p=>p[0])]
})
function ground(x,y){
 const u=clamp((x+2176)/16,0,271.99),v=clamp((y+1344)/16,0,167.99)
 const i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,t=meta.terrain
 const z=(a+b<=1?t[j][i]*(1-a-b)+t[j][i+1]*a+t[j+1][i]*b:t[j+1][i+1]*(a+b-1)+t[j][i+1]*(1-b)+t[j+1][i]*(1-a))/100
 const s=x-321.08
 const ease=t=>{t=clamp(t,0,1);return t*t*(3-2*t)}
 for(let [px,py,level,rings] of shorePatches){
  if(Math.abs(x-px)>16.001||Math.abs(y-py)>16.001)continue
  let d=rings.some(ring=>inside(x,y,ring))?0:999
  for(const ring of rings)for(let j=1;j<ring.length&&d>0;j++){
   const [a,b]=ring[j-1],dx=ring[j][0]-a,dy=ring[j][1]-b
   const k=clamp(((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy||1),0,1)
   d=Math.min(d,Math.hypot(x-a-k*dx,y-b-k*dy))
  }
  return level+(z-level)*clamp((d-.4)/6,0,1)+.41
 }
 if(s>0&&s<244.25&&Math.abs(y+589.81-.02794*s)<9.6)return 18.24+6.8*ease(s/91)+.98*Math.sin(s/244*Math.PI)-10.087*ease((s-98)/146)
 return z+.41
}
const solids=new Map(),bySid=new Map(sets.buildings.map(g=>[g.sid,g]))
function inside(x,y,ring){
 let c=false
 for(let i=1;i<ring.length;i++){
  let [a,b]=ring[i-1],[u,v]=ring[i]
  if((b>y)!=(v>y)&&x<(u-a)*(y-b)/(v-b)+a)c=!c
 }
 return c
}
function indexSolid(rings,base,top){
 let xs=rings[0].map(p=>p[0]),ys=rings[0].map(p=>p[1])
 for(let i=Math.floor(Math.min(...xs)/48);i<=Math.floor(Math.max(...xs)/48);i++)
  for(let j=Math.floor(Math.min(...ys)/48);j<=Math.floor(Math.max(...ys)/48);j++){
   let k=i+','+j
   if(!solids.has(k))solids.set(k,[])
   solids.get(k).push({rings,base,top})
  }
}
for(let [sid,rings] of meta.footprints){
 const g=bySid.get(sid);if(g)indexSolid(rings,g.z-3,g.zmax)
}
function boxSolid(x,y,w,h,z,t){indexSolid([[[x-w,y-h],[x+w,y-h],[x+w,y+h],[x-w,y+h],[x-w,y-h]]],z,t)}
for(let i of [4.16,9.66,13.87])for(let s of [-1,1])for(let u of [-1,1])boxSolid(-123.78+i*s,-653.21+1.82*u,.91,.91,4,19)
boxSolid(-123.78,-653.21,15,2.6,13.2,20.5)
boxSolid(656,-660,2.5,2.5,15,50)
function blocked(x,y,z){
 if(Math.abs(x)>1980||Math.abs(y)>1180)return true
 for(let r of solids.get(Math.floor(x/48)+','+Math.floor(y/48))||[]){
  if(z>r.top+.35||z<r.base-.45)continue
  if(inside(x,y,r.rings[0])&&!r.rings.slice(1).some(h=>inside(x,y,h)))return true
 }
 return false
}
function openWater(x,y){
 return meta.water.some(r=>inside(x,y,r))&&!meta.walkBridges.some(r=>inside(x,y,r))
}
let pilot=null,pressed=new Set(),intro=0,rcLast=0,savedRes=1,lastTick=0,photoActive=false
function leavePilot(){
 if(!pilot)return
 let p=pilot;pilot=null;pressed.clear();document.body.classList.remove('pilot');$('control').hidden=true
 V={x:p.eye.x,y:p.eye.y,z:ground(p.eye.x,p.eye.y),w:127,a:-p.yaw/rad,p:40};active=-1;shadeDirty=dirty=true
}
function enterPilot(walk){
 stopTour();flying=null;closeAll();closePhoto()
 const d=sel|| (active===0?lookup.get('southgate'):V)
 let [i]=snap(d),[x,y]=nodes[i]
 if(d.key==='southgate'){x=-123.78;y=-671}
 function valid(x,y){return !blocked(x,y,ground(x,y)+1.67)&&(!walk||!openWater(x,y))}
 if(!valid(x,y)){
  let t=nodes.filter(([u,v])=>Math.hypot(u-x,v-y)<140&&valid(u,v)).sort((a,b)=>Math.hypot(a[0]-x,a[1]-y)-Math.hypot(b[0]-x,b[1]-y))[0]
  if(t)[x,y]=t;else{x=-123.78;y=-670}
 }
 const yaw=Math.atan2(d.x-x,d.y-y)
 let z=ground(x,y)+(walk?1.66:42)
 pilot={walk,eye:vec(x,y,z),yaw,pitch:walk?.057:-.55,velocity:vec(0,0,0)}
 clearSel();active=-1;$('control').hidden=false;$('lift').hidden=walk;document.body.classList.add('pilot')
 shadeDirty=dirty=true
}
function updateEye(){
 const {eye,yaw,pitch}=pilot
 cam.position.copy(eye);cam.aspect=W/H;cam.near=.075;cam.far=5500;cam.fov=compact?69:60
 cam.lookAt(eye.x+Math.sin(yaw)*Math.cos(pitch),eye.y+Math.cos(yaw)*Math.cos(pitch),eye.z+Math.sin(pitch))
 cam.updateProjectionMatrix();cam.updateMatrixWorld()
 V={x:eye.x,y:eye.y,z:eye.z,a:-yaw/rad,p:15,w:pilot.walk?88:Math.max(156,eye.z*1.9)}
}
function locomotion(dt){
 const p=pilot,A=p.yaw,c=Math.cos(A),s=Math.sin(A)
 const k=(a,b)=>Number(pressed.has(a)||pressed.has(b))
 let f=k('KeyW','ArrowUp')-k('KeyS','ArrowDown'),r=k('KeyD','ArrowRight')-k('KeyA','ArrowLeft'),lift=k('KeyE')-k('KeyQ')
 let speed=(p.walk?2.65:23)*(k('ShiftLeft','ShiftRight')?2.7:1)
 p.velocity.lerp(vec(f*s+r*c,f*c-r*s,p.walk?0:lift).normalize().multiplyScalar(speed),1-Math.exp(-dt*10))
 const count=Math.max(1,Math.ceil(p.velocity.length()*dt/.31))
 for(let j=0;j<count;j++){
  const t=p.eye.clone().addScaledVector(p.velocity,dt/count),g=ground(t.x,t.y)
  t.z=p.walk?g+1.66:clamp(t.z,g+1.5,1200)
  if(blocked(t.x,t.y,t.z)||blocked(t.x,t.y,t.z-1.12))break
  if(p.walk&&(openWater(t.x,t.y)||Math.abs(g+1.66-p.eye.z)>1))break
  p.eye.copy(t)
 }
 $('hud').textContent=(p.walk?'步行':'飞行 · 离地 '+Math.round(p.eye.z-ground(p.eye.x,p.eye.y))+' 米')+(compact?'　拖动转向':'　WASD 移动　拖动转向'+(p.walk?'':'　Q / E 升降'))
 invalid()
}
function forcedPose(a){
 flying=null;active=-1;V={x:a[0],y:a[1],z:a[2],a:a[3],p:a[4],w:a[5]};shadeDirty=dirty=true
}
function movie(t){
 let u=clamp(t*20,0,track.length-1),a=Math.floor(u),b=Math.min(a+1,track.length-1)
 const q=track[a].map((v,i)=>v+(track[b][i]-v)*(u-a))
 forcedPose(q)
 $('line').style.width=t/54*100+'%'
 $('endtitle').style.opacity=clamp((t-50.8)/1.2,0,1)
 $('chapter').textContent=['广州 · 五山','南门牌坊','稻香草海','行政楼','洪泽湖','红满堂','图书馆','教学区','紫荆桥','泰山区','启林北试验田','五山校区'][[4.5,9.3,13.2,17.8,20,24,27,32,37,40,46,55].findIndex(a=>a>t)]
 $('chapter').hidden=t>50
}
function startFilm(){
 if(!track.length)return
 leavePilot();closePhoto();stopTour();clearSel();closeAll();flying=null;lightMode(1)
 document.body.classList.add('cinematic');$('cinema').hidden=false;intro=performance.now();movie(0)
}
function stopFilm(){
 intro=0;document.body.classList.remove('cinematic');$('cinema').hidden=true
 forcedPose(compact?[-487,-353,22,13,28,234]:[-487,-355,26,19,26,320]);highlightZone()
}
let slowFrames=0,fastFrames=0
function tick(now){
 const dt=Math.max(.001,Math.min(.065,(now-lastTick)/1000));lastTick=now
 if(intro){let t=(now-intro)/1000;if(t>54)stopFilm();else movie(t)}
 if(pilot)locomotion(dt)
 if(!auditMode&&$('quality').selectedIndex===0&&(pilot||intro||flying||tour)){
   const target=compact?.035:.019
   slowFrames=dt>target?slowFrames+1:Math.max(0,slowFrames-2)
   fastFrames=dt<target*.81?fastFrames+1:0
   if(slowFrames>22||fastFrames>135){
    const next=clamp(rd.getPixelRatio()+(slowFrames>22?-.15:.1),.68,lite?.75:Math.min(devicePixelRatio,compact?1.5:1.25))
    if(Math.abs(next-rd.getPixelRatio())>.02){rd.setPixelRatio(next);invalid()}
    slowFrames=fastFrames=0
   }
 }
 if(!auditMode&&now-rcLast>65&&V.w<1450&&!document.hidden){rcLast=now;dirty=true}
}
function highRes(){
 savedRes=rd.getPixelRatio();rd.setPixelRatio(Math.min(4,Math.max(savedRes,3200/Math.max(W,H))));rd.render(scene,cam)
}
function restoreRes(){rd.setPixelRatio(savedRes);invalid()}
const photoPos={
 'photo-adminW':[-542,-329,22,1,-6,29],
 'photo-wet':[-482,-341,26,40,5,225],
 'photo-lib':[-482,-110,24,11,5,101],
 'photo-cow':[-614,-388,8.3,-70,5,8.6]
}
let compareAspect=1
function align(ref){
 compareAspect=ref.width/ref.height
 forcedPose(ref.pose||photoPos[ref.id])
 $('overlay').src=ref.image||'references/'+ref.file
 const method=ref.pose?'特征点拟合，检查点均方根误差 '+ref.rmse+' 像素（图宽 960）':'近似机位，未标定'
 $('source').innerHTML=esc(ref.date)+' · '+esc(ref.author)+' · <a target="_blank" rel="noopener" href="'+esc(ref.licenseUrl)+'">'+esc(ref.license)+'</a> · <a rel="noopener" target="_blank" href="'+esc(ref.url)+'">查看来源</a><br>'+method+'。可拖动或缩放微调。'
}
function closePhoto(){
 photoActive=false;document.body.classList.remove('compareMode');$('compare').hidden=$('overlay').hidden=true
}
function showPhoto(ref){
 stopTour();leavePilot();closeAll();photoActive=true;document.body.classList.add('compareMode')
 $('compare').hidden=$('overlay').hidden=false
 $('overlay').style.opacity=$('opacity').value/100
 $('refPick').value=ref.id;align(ref)
}
function addCompare(d){
 const node=el('div','grade')
 node.textContent='精度 '+(['614119172','614119184','614119155','205489317'].includes(d.key)?'B · 轮廓与多源推算':'C · 位置或细节含估算')
 $('info').querySelector('h2').after(node)
 const photo=photoData.find(o=>o.key===d.key)
 if(photo){
  const b=el('button','reference');b.textContent='实景对照　↗';b.onclick=()=>showPhoto(photo);node.after(b)
 }
}
function dismissStudio(){
 if(intro){stopFilm();return true}
 if(pilot){leavePilot();return true}
 if(photoActive){closePhoto();return true}
 return false
}
function bootStudio(){
 $('discover').onclick=()=>{let show=$('studio').hidden;closeAll();$('studio').hidden=!show}
 $('fold').onclick=closeAll
 for(let k of ['southgate','614119172','lawn','hongze','205489317','bull','614119155','614119184','clock']){
  const d=lookup.get(k);if(!d)continue
  let btn=el('button','');btn.textContent=({bull:'铜牛',614119155:'五号楼'})[k]||d.name;btn.onclick=()=>choose(d);$('spots').append(btn)
 }
 for(let [k] of lightModes)$('weather').add(new Option(k))
 $('weather').onchange=e=>lightMode(e.target.selectedIndex)
 $('season').onchange=e=>{shared.season.value=e.target.selectedIndex;invalid()}
 $('time').onclick=()=>lightMode(night?1:5)
 $('quality').onchange=e=>{rd.setPixelRatio([Math.min(devicePixelRatio,compact?1.5:1.25),.72,Math.min(2,Math.max(1.5,devicePixelRatio))][e.target.selectedIndex]);invalid()}
 $('replay').onclick=startFilm;$('skip').onclick=stopFilm
 $('walk').onclick=()=>enterPilot(true);$('drone').onclick=()=>enterPilot(false)
 $('stopPilot').onclick=leavePilot
 for(let b of document.querySelectorAll('[data-code]')){
  b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);pressed.add(b.dataset.code)}
  b.onpointerup=b.onlostpointercapture=b.onpointercancel=()=>pressed.delete(b.dataset.code)
 }
 window.addEventListener('blur',()=>pressed.clear())
 window.addEventListener('keydown',e=>{if(pilot&&!e.target.matches('input,select')){pressed.add(e.code);e.preventDefault()}})
 window.addEventListener('keyup',e=>pressed.delete(e.code))
 $('bookmark').onclick=()=>{try{localStorage.setItem('scau.view2',JSON.stringify(V));toast('已保存当前机位')}catch{toast('浏览器禁止了本地存储')}}
 $('backTo').onclick=()=>{try{let saved=JSON.parse(localStorage.getItem('scau.view2'));if(!saved)return toast('请先保存一个机位');stopTour();clearSel();closeAll();active=-1;move(saved)}catch{toast('无法读取机位')}}
 $('pairing').onclick=()=>{window.open(window.localCompare||'compare.html','_blank','noopener')}
 $('cleanShot').onclick=()=>$('shot').click()
 for(let ref of photoData)$('refPick').add(new Option((lookup.get(ref.key)?.name||'地标')+' · '+ref.view.split(/[。，]/)[0],ref.id))
 $('photoTour').onclick=()=>showPhoto(photoData.find(q=>q.key===sel?.key)||photoData.find(q=>q.key==='southgate')||photoData[0])
 $('resetRef').onclick=$('refPick').onchange=()=>align(photoData.find(x=>x.id===$('refPick').value))
 $('opacity').oninput=e=>$('overlay').style.opacity=e.target.value/100
 $('compEnd').onclick=closePhoto
 $('ownPhoto').onchange=e=>{let f=e.target.files[0];if(!f)return;let r=new FileReader();r.onload=()=>{$('overlay').src=r.result;$('source').textContent='本机临时图片，未上传'};r.readAsDataURL(f)}
 lightMode(1)
 if(lite){$('quality').selectedIndex=1;rd.setPixelRatio(.72)}
 if(!location.hash&&!auditMode&&!lite&&!matchMedia('(prefers-reduced-motion: reduce)').matches)startFilm()
}
function capture(t){
 movie(t);updateCamera();renderWorld(t*1000);rd.render(scene,cam);dirty=false
 return ![...bins.values()].some(b=>b.loading)
}
const twin={capture,movie,forcedPose,ground,blocked,openWater,lightMode,enterPilot,leavePilot,get pilot(){return pilot},get ready(){return ![...bins.values()].some(b=>b.loading)},get eye(){return cam.position},invalidate:()=>{shadeDirty=dirty=true},get intro(){return intro}}
