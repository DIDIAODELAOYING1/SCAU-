import * as T from 'three';
const $=id=>document.getElementById(id), el=(tag,cls)=>{let b=document.createElement(tag);b.className=cls;return b}
const ico={search:'M18 10a8 8 0 1 1-16 0a8 8 0 1 1 16 0M16 16l6 6',route:'M4 7a3 3 0 1 1 6 0a3 3 0 1 1-6 0M14 17a3 3 0 1 1 6 0a3 3 0 1 1-6 0M10 7h8a2.5 2.5 0 0 1 0 5H6a2.5 2.5 0 0 0 0 5h8',layers:'M2 7l10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',moon:'M20.7 14.5A9.5 9.5 0 0 1 9.5 3.3a9 9 0 1 0 11.2 11.2Z',sun:'M17 12a5 5 0 1 1-10 0a5 5 0 1 1 10 0M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1 1M18 18l1 1M5 19l1-1M18 6l1-1',home:'M3 10l9-7 9 7v10H3ZM9 20v-7h6v7',up:'M3 9V4h5M16 4h5v5M3 15v5h5M16 20h5v-5M8 8h8v8H8z',shot:'M3 7h4l2-3h6l2 3h4v13H3zM16 13a4 4 0 1 1-8 0a4 4 0 1 1 8 0',plus:'M4 12h16M12 4v16',minus:'M4 12h16',play:'M6 4l13 8L6 20Z',pause:'M8 5v14M16 5v14',left:'M15 5l-7 7 7 7',right:'M9 5l7 7-7 7',x:'M6 6l12 12M18 6L6 18',help:'M22 12a10 10 0 1 1-20 0a10 10 0 1 1 20 0M12 16v.3M12 12.5V8'};
const icon=k=>'<svg viewBox="0 0 24 24"><path d="'+ico[k]+'"/></svg>'
document.querySelectorAll('[data-icon]').forEach(e=>e.outerHTML=icon(e.dataset.icon))
const C=$('map'),vec=(x,y,z)=>new T.Vector3(x,y,z),rad=Math.PI/180,clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),esc=v=>String(v||'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
let msgid;function toast(t){$('message').textContent=t;$('message').hidden=false;clearTimeout(msgid);msgid=setTimeout(()=>$('message').hidden=true,3400)}
async function launch(){
const raw=atob($('payload').textContent.trim()),bytes=new Uint8Array(raw.length)
for(let j=0;j<raw.length;j++)bytes[j]=raw.charCodeAt(j)
$('payload').remove()
const data=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
const len=new DataView(data).getUint32(0,true),meta=JSON.parse(new TextDecoder().decode(new Uint8Array(data,4,len)))
const scene=new T.Scene(), cam=new T.PerspectiveCamera(),ray=new T.Raycaster(),rd=new T.WebGLRenderer({canvas:C,alpha:true,antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'})
cam.up.set(0,0,1);rd.setClearColor(0,0);rd.autoClear=true
const loader=new T.TextureLoader(), [ao,plinth,glow]=await Promise.all(['__AO__','__BASE__','__GLOW__'].map(s=>loader.loadAsync('data:image/png;base64,'+s)))
const smSize=Math.min(innerWidth<760?3072:6144,rd.capabilities.maxTextureSize),lightCam=new T.OrthographicCamera(-1600,1600,1600,-1600,20,7500)
const sm=new T.WebGLRenderTarget(smSize,smSize,{depthTexture:new T.DepthTexture(smSize,smSize,T.UnsignedIntType)})
const sun=vec(-.66,-.55,1.02).normalize(),dmat=new T.MeshBasicMaterial({side:T.DoubleSide})
let sunMatrix=new T.Matrix4(),night=false,dirty=true,shadeDirty=true,labels=true,sel=null,flying=null,tour=false,paused=false,active=0,routeState=false,measuring=0
const shared={shade:{value:sm.depthTexture},sunMatrix:{value:sunMatrix},light:{value:sun},ao:{value:ao},night:{value:0},heat:{value:0},size:{value:smSize},picked:{value:-5},fade:{value:1},showAO:{value:1}}
shared.glow={value:glow}
const material=new T.ShaderMaterial({uniforms:shared,side:T.DoubleSide,
vertexShader:`attribute vec3 tint;attribute vec3 datum;
varying vec3 wp;varying vec3 albedo;varying vec3 info;
void main(){wp=position;albedo=tint;info=datum;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
fragmentShader:`
varying vec3 wp; varying vec3 albedo; varying vec3 info;
uniform float size,night,heat,picked,fade,showAO;
uniform vec3 light;uniform sampler2D shade,ao,glow;uniform mat4 sunMatrix;
float shadow(vec3 p, float bias){
vec3 q=(sunMatrix*vec4(p,1.)).xyz*.5+.5;
if(min(min(q.x,q.y),min(1.-q.x,1.-q.y))<.002)return 1.;
float sum=0.;
for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
float z=texelFetch(shade,ivec2(q.xy*size)+ivec2(i,j),0).r;
sum+=step(q.z-bias,z);
}
return sum/9.;
}
void main(){
vec3 n=normalize(cross(dFdx(wp),dFdy(wp)));float facing=dot(n,light),b=max(0.,facing);
float lit=shadow(wp,(.48+2.2*sqrt(max(0.,1.-b*b))/max(b,.14))*fade);
vec3 color=albedo;
if(info.x>0. && heat>.5)color=mix(vec3(1.,.884,.56),vec3(.72,.18,.12),clamp((info.y-5.)/34.,0.,1.));
float contact=1.;
if(info.z>0.)contact=mix(1.,texture2D(ao,wp.xy/vec2(4320.,2640.)+.5).r,showAO);
vec3 ambient=vec3(.594,.654,.723)+.077*n.z;
vec3 base=color*(ambient+vec3(.47,.418,.328)*b*lit)*contact;
if(info.z>1.5&&info.z<2.5)base=base*(.97+.028*sin(wp.y*2.+.9*sin(wp.x*.5)))+vec3(.02,.05,.05)*lit;
if(info.z>2.5)base=color*(vec3(.58,.666,.708)+vec3(.56,.52,.41)*b*lit+.03*n.z);
if(night>.0){
vec3 dusk=base*vec3(.37,.52,.65)+vec3(.025,.047,.092);
float lightpool=texture2D(glow,wp.xy/vec2(4320.,2640.)+.5).r;
dusk+=vec3(.63,.335,.088)*lightpool*(info.z>2.5?.26:1.);
if(color.r>.995&&abs(color.g-.87)<.02&&abs(color.b-.54)<.025)dusk=vec3(1.,.87,.5);
if(info.x>0. && abs(n.z)<.6 && color.b>color.r+.05 && color.g>.37 && color.r<.58 && heat<.5){
float ran=fract(sin(dot(floor(wp/vec3(5.,5.,3.6)),vec3(1.22,3.54,12.13)))*1301.65);
if(ran>.44)dusk=mix(vec3(.99,.63,.28),vec3(1.,.89,.62),ran);
}
base=mix(base,dusk,night);
}
if(abs(info.x-picked)<.25)base=mix(base,vec3(1.,.79,.31),.11);
gl_FragColor=vec4(base,1.);
}`})
let offset=4+len
const sets={},pickedList=[],groups=meta.groups
groups.forEach((g,k)=>{
 g.offset=offset;offset+=g.n*40;g.num=k+1
 let key=g.layer
 if(key==='icons')key='buildings'
 ;(sets[key]??=[]).push(g)
})
const meshes={},casters=[],all=[]
for(let [key,gg] of Object.entries(sets)){
 const n=gg.reduce((s,g)=>s+g.n,0),geo=new T.BufferGeometry(),pos=new Float32Array(n*9),tint=new Uint8Array(n*9),id=new Float32Array(n*9)
 let off=0,flag=key==='trees'?3:key==='water'?2:['buildings','viaduct','city'].includes(key)?0:1
 for(let g of gg){
   pos.set(new Float32Array(data,g.offset,g.n*9),off*9)
   let col=new Uint8Array(data,g.offset+g.n*36,g.n*4)
   for(let i=0;i<g.n;i++){
    for(let j=0;j<3;j++){
      let a=(off+i)*9+3*j
      tint[a]=col[4*i];tint[a+1]=col[4*i+1];tint[a+2]=col[4*i+2]
      id[a]=key==='buildings'||key==='sports'||g.key==='qilinfield'?g.num:0;id[a+1]=g.height_m||0;id[a+2]=flag
    }
   }
   off+=g.n
 }
 geo.setAttribute('position',new T.BufferAttribute(pos,3));geo.setAttribute('tint',new T.BufferAttribute(tint,3,true));geo.setAttribute('datum',new T.BufferAttribute(id,3))
 const o=new T.Mesh(geo,material);o.name=key;o.geometry.computeBoundingSphere();meshes[key]=o;scene.add(o);all.push(o)
 if(['buildings','trees','city','viaduct'].includes(key)){casters.push(o);o.layers.enable(1)}
 if(key==='buildings')pickedList.push(o)
}
const floor=new T.Mesh(new T.PlaneGeometry(4320,2640),new T.MeshBasicMaterial({map:plinth,transparent:true,alphaMap:plinth,opacity:.34,color:0x35534a,depthWrite:false}))
floor.position.set(13,15,-71);scene.add(floor)
lightCam.layers.set(1)
const marks=meta.marks,lookup=new Map(marks.map(d=>[d.key,d])),places=[]
for(let d of sets.buildings){
 let q=lookup.get(d.key||d.osm_id)
 if(q){Object.assign(q,{src:d,zmax:d.zmax,z:d.z,num:d.num,x:d.x,y:d.y,aliases:d.aliases||''});d.place=q}
 else {d.place={...d,src:d,key:d.osm_id==='1492101746'?'1492101746':d.sid,view_m:clamp(d.extent*2.1,90,460),azimuth:18};places.push(d.place)}
}
const courtNorth={x:1172,y:337,z:meta.courts.find(q=>q.zone==='启林北').z,key:'northcourts',name:'启林北球场',kind:'球场群',view_m:185,azimuth:13,pitch:51,description:'西侧粉蓝色场地用于匹克球等运动，东侧为篮球场和排球场。通过运动场目录可定位单片场地。'}
lookup.set(courtNorth.key,courtNorth);places.push(courtNorth)
for(const q of meta.courts){lookup.set(q.key,q);places.push(q)}
places.unshift(...marks)
$('treecount').textContent=meta.trees.toLocaleString()
$('citycount').textContent=meta.cityCount
const extraNames={taishan:'泰山操场 泰山区运动场 东区运动场 东区操场 泰山足球场 泰山田径场 泰山看台',huashan:'华山操场 华山区运动场 华山足球场 华山田径场',liuyi:'六一操场 燕山运动场 六一区运动场 燕山操场 六一足球场 六一田径场',qilin:'启林操场 启林南操场 启林运动场 启林南足球场 蓝色跑道 启林南田径场',nonglin:'农林讲习所 农业讲习所 農林講習所 门楼 农讲所',qilinfield:'启林北实验田 启林北农场 试验田 实验田 农学院教学科研基地 农事训练中心农学站 智慧小院',zijing:'泰山大桥 紫荆大桥 高架桥 树木园到泰山 泰山桥 华南快速路跨线桥',s4:'华南快速路高架桥 华南快速干线 高架 立交 S4',317102401:'西园食堂 西园三楼',360207032:'华农酸奶馆 航天稻田 六气本草花境',canopy:'林荫道 竹柏',solarterms:'24节气',bauhinia:'花海 紫荆花',southgate:'正门 茶山牌坊 南门',westgate:'地铁口 西南门',ningyin:'宁荫湖',xihu:'星湖',zhaoyang:'邵阳湖',poyang:'鄱阳湖',lawn:'行政楼草坪',1492101744:'竞赛馆 体育中心 奥冠体育 华农体育馆 华农综合体育馆',614119155:'五号楼 5号楼 校史展览馆',360701428:'国立中山大学天文台'}
places.forEach((d,i)=>{d.idx=i;d.keywords=[d.name,d.aliases,extraNames[d.key],d.src?.name,d.src?.zone,d.src?.kind,d.src?.osm_id].join(' ').replaceAll(' ','').toLowerCase()})
let W,H,V={x:0,y:0,z:4,a:12,p:48,w:3550}
const zones=[['全校',0,-118,4900,5,48],['主区',-466,-28,2200,8,52],['华山',-1135,140,1050,12,49],['六一',-85,491,915,-7,48],['启林',1092,287,1170,12,54],['泰山',966,-599,1180,-8,51]]
function fit(w){return w*Math.max(1,W/H*.51)}
function state(k){let [n,x,y,w,a,p]=zones[k];if(k===0&&W/H<.8)return {x:115,y:42,z:4,a:88,p:58,w:Math.max(3100,W/H*5500)};if(k===1)w=Math.max(2280,W/H*1540);return {x,y,z:4,a,p,w:fit(w)}}
function resize(){
 W=innerWidth;H=innerHeight
 rd.setPixelRatio(Math.min(Math.max(devicePixelRatio,1.25),2));rd.setSize(W,H,false);if(active>=0&&!tour&&!sel)V=state(active)
 dirty=shadeDirty=true
}
resize();window.onresize=resize
function invalid(){dirty=true}
function move(q,duration=850){
 let end={...V,...q};end.a=V.a+((end.a-V.a)%360+540)%360-180
 flying={end,start:{...V},time:performance.now(),duration};invalid()
}
function updateCamera(){
 const a=V.a*rad,p=V.p*rad,w=V.w,dist=w*(1.13+.72*clamp((w-260)/2000,0,1)),aspect=W/H
 cam.aspect=aspect;cam.fov=2*Math.atan(w/2/aspect/dist)/rad
 cam.near=Math.max(.15,dist*.026);cam.far=Math.max(5500,dist*2.4)
 cam.position.set(V.x+dist*Math.cos(p)*Math.sin(a),V.y-dist*Math.cos(p)*Math.cos(a),V.z+dist*Math.sin(p))
 cam.lookAt(V.x,V.y,V.z);cam.updateProjectionMatrix();cam.updateMatrixWorld()
}
function shadows(){
 const r=V.w>1650?2460:Math.max(V.w*1.12,190),p=V.w>1650?vec(0,0,0):vec(V.x,V.y,0)
 lightCam.up.set(0,0,1);lightCam.position.copy(p).addScaledVector(sun,3700);lightCam.lookAt(p)
 Object.assign(lightCam,{left:-r,right:r,top:r,bottom:-r});lightCam.updateProjectionMatrix();lightCam.updateMatrixWorld()
 sunMatrix.multiplyMatrices(lightCam.projectionMatrix,lightCam.matrixWorldInverse)
 shared.fade.value=2*r/smSize/7480
 scene.overrideMaterial=dmat;rd.setRenderTarget(sm);rd.render(scene,lightCam);rd.setRenderTarget(null);scene.overrideMaterial=null;shadeDirty=false
}
function zone(k){
 stopTour();clearSel();closeAll();active=k;move(state(k));highlightZone()
}
function highlightZone(){[...$('zones').children].forEach((b,i)=>b.classList.toggle('active',active===i||i===zones.length&&sel?.key==='zijing'))}
zones.forEach(([name],i)=>{const b=el('button','');b.textContent=name;b.onclick=()=>zone(i);$('zones').appendChild(b)});highlightZone()
const bridgeButton=el('button','');bridgeButton.id='bridge';bridgeButton.textContent='紫荆桥';bridgeButton.onclick=()=>choose(lookup.get('zijing'));$('zones').appendChild(bridgeButton)
const primary=['614119172','southgate','zijing','qilinfield','614119155','1492101744','614119184','957193796','205495146','huashan','liuyi','arboretum','ningyin','s4']
const tags=[...marks].sort((a,b)=>(primary.indexOf(a.key)+1||100)-(primary.indexOf(b.key)+1||100)).map(q=>{
 const b=el('button','tag'+(q.key==='614119172'?' solid':q.kind==='湖泊'?' lake':''));b.textContent=q.name;b.onclick=()=>choose(q);$('labels').append(b);return {q,b}
})
function updateOverlay(){
 let taken=[],count=0;const small=W<690
 document.body.classList.toggle('inside',active!==0)
 for(let {q,b} of tags){
   b.hidden=true
   if(!labels||tour||q.kind==='运动场'&&!meshes.sports.visible||q.key==='qilinfield'&&!meshes.garden.visible||(['zijing','s4'].includes(q.key)&&!meshes.viaduct.visible)||(['canopy','bauhinia'].includes(q.key)&&!meshes.trees.visible)||V.w<260||sel&&V.w<550||q===sel||V.w>2450&&!primary.includes(q.key)||(!meshes.buildings.visible&&q.num))continue
   if((V.w>2100||small&&V.w>1200)&&count>=(small?6:10))continue
   let v=vec(q.x,q.y,q.zmax||q.z+2).project(cam)
   if(v.z>1||v.z< -1)continue
   let x=(v.x+1)*W/2,y=(1-v.y)*H/2-20,w=q.name.length*12+25
   if(x<w/2+10||x>W-w/2-10||y<(small?146:95)||y>H-108||taken.some(r=>Math.abs(x-r.x)<(w+r.w)*.5+8&&Math.abs(y-r.y)<54))continue
   if(!$('info').hidden&&x<335&&y>H-418||routeState&&x>W-380&&y<454||x<265&&y<(V.w<1850?237:125)||x>W-98&&y>H-430)continue
   b.hidden=false;b.style.left=Math.round(x)+'px';b.style.top=Math.round(y)+'px';taken.push({x,y,w});count++
 }
 $('north').lastElementChild.style.transform='rotate('+V.a+'deg)'
 let mpp=V.w/W,dist=10**Math.floor(Math.log10(mpp*104));if(dist*5/mpp<=116)dist*=5;else if(dist*2/mpp<=116)dist*=2
 $('scalelabel').textContent='约 '+(dist>=1000?dist/1000+' km':dist+' m');$('scale').style.width=dist/mpp+'px'
 $('minimap').hidden=V.w>1850||H<655
 if(!$('minimap').hidden){
 let c=$('minimap').firstElementChild.getContext('2d');c.clearRect(0,0,306,164);c.save();c.translate(153,78);c.scale(.092,-.092)
 for(let p of meta.outline){c.beginPath();for(let u of p)c.lineTo(...u);c.closePath();c.fillStyle='#c9ddbe';c.fill();c.lineWidth=9;c.strokeStyle='#7aab8a';c.stroke()}
 c.translate(V.x,V.y);c.rotate(V.a*rad);c.lineWidth=18;c.strokeStyle='#bc623b';c.strokeRect(-V.w*.4,-V.w*H/W*.38,V.w*.8,V.w*H/W*.76);c.fillStyle='#ae4c28';c.beginPath();c.arc(0,0,30,0,7);c.fill();c.restore()
 }
}
let last=0
function frame(now){
 requestAnimationFrame(frame)
 if(flying){
  let {start,end,time,duration}=flying,u=clamp((now-time)/duration,0,1),k=u*u*(3-2*u)
  for(let j in V)V[j]=j==='w'?Math.exp(Math.log(start.w)*(1-k)+Math.log(end.w)*k):start[j]+(end[j]-start[j])*k
  if(u>=1){flying=null;shadeDirty=true}
  invalid()
 }else if(tour&&!paused){V.a+=Math.min(80,now-last)*.0028;invalid()}
 last=now
 if(!dirty)return
 updateCamera();if(shadeDirty)shadows()
 rd.render(scene,cam);updateOverlay();dirty=false
}
