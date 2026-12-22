// Layer assembly. Tile scripts contain a compressed block, never remote data.
const atlases=await Promise.all(['__ATLAS0__','__ATLAS1__','__ATLAS2__'].map(x=>loader.loadAsync('data:image/jpg;base64,'+x)))
for (let [k,t] of atlases.entries()){t.flipY=false;t.anisotropy=4;shared['atlas'+k]={value:t}}
for(let [k,value] of Object.entries({clock:0,wet:0,warm:0,season:0,mist:.00048,exposure:1,mirrorOn:0,mirror:new T.Texture(),mirrorM:new T.Matrix4()}))shared[k]={value}
const material=new T.ShaderMaterial({uniforms:shared,side:T.DoubleSide,
vertexShader:`attribute vec3 tint,datum; varying vec3 wp,albedo,info; void main(){wp=position;albedo=tint;info=datum;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
fragmentShader:`/*V2_PBR*/`})
const sky=new T.Mesh(new T.SphereGeometry(1,32,16),new T.ShaderMaterial({uniforms:shared,depthWrite:false,side:T.BackSide,
vertexShader:`varying vec3 dir;void main(){dir=position;vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position=p.xyww;}`,
fragmentShader:`/*V2_SKY*/`}))
sky.frustumCulled=false;sky.renderOrder=-4;scene.add(sky)
let offset=4+len
const sets={},pickedList=[],groups=meta.groups,meshes={},casters=[],all=[],bins=new Map()
groups.forEach((g,k)=>{
 g.offset=offset;offset+=g.n*40;g.num=k+1
 const key=g.layer==='icons'?'buildings':g.layer
 ;(sets[key]??=[]).push(g)
})
function meshOf(key,gg,data){
 const n=gg.reduce((s,g)=>s+g.n,0),geo=new T.BufferGeometry(),pos=new Float32Array(n*9),tint=new Uint8Array(n*9),id=new Float32Array(n*9)
 let off=0,flag=({water:2,city:4,road:5,street:5,ground:6,garden:7,buildings:0,viaduct:8})[key]??1
 for(const g of gg){
   pos.set(new Float32Array(data,g.offset,g.n*9),off*9)
   const col=new Uint8Array(data,g.offset+g.n*36,g.n*4)
   for(let i=0;i<g.n;i++){
    for(let j=0;j<3;j++){
      let a=(off+i)*9+3*j
      tint[a]=col[4*i];tint[a+1]=col[4*i+1];tint[a+2]=col[4*i+2]
      id[a]=key==='buildings'||key==='sports'||g.key==='qilinfield'?g.num:0;id[a+1]=key==='buildings'?(g.height_m||0):0;id[a+2]=flag
    }
   }
   off+=g.n
 }
 geo.setAttribute('position',new T.BufferAttribute(pos,3));geo.setAttribute('tint',new T.BufferAttribute(tint,3,true));geo.setAttribute('datum',new T.BufferAttribute(id,3))
 const o=new T.Mesh(geo,material);o.name=key;o.geometry.computeBoundingSphere()
 if(['buildings','city','viaduct'].includes(key))o.layers.enable(1)
 return o
}
for(const [key,gg] of Object.entries(sets)){
 let o
 if(key==='buildings'){
  o=new T.Group()
  const temp=new Map()
  for(let g of gg){let k=g.tile||'always';if(!temp.has(k))temp.set(k,[]);temp.get(k).push(g)}
  for(let [k,gs] of temp){
   let coarse=meshOf(key,gs,data);o.add(coarse)
   if(k!=='always')bins.set(k,{k,coarse,s:coarse.geometry.boundingSphere,loading:false})
  }
 }else if(key==='trees')o=new T.Group()
 else o=meshOf(key,gg,data)
 o.name=key;meshes[key]=o;scene.add(o);all.push(o)
}
lightCam.layers.set(1)
window.scauTile=async(k,b)=>{
 const bin=bins.get(k)
 try{
 const raw=Uint8Array.from(atob(b),x=>x.charCodeAt(0))
 const buffer=await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
 const size=new DataView(buffer).getUint32(0,true);let i=size+4
 const gs=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,4,size))).map(([index,n])=>{const g={...groups[index],n,offset:i};i+=40*n;return g})
 bin.fine=meshOf('buildings',gs,buffer);bin.fine.visible=false;meshes.buildings.add(bin.fine)
 }finally{bin.loading=false;invalid()}
}
function stream(bin){
 if(window.localTiles?.[bin.k]){bin.loading=true;window.scauTile(bin.k,window.localTiles[bin.k]);return}
 const element=document.createElement('script');element.src='tiles/'+bin.k+'.js';bin.loading=true
 element.onload=()=>element.remove()
 element.onerror=()=>{element.remove();bin.loading=false;bin.failed=true;toast('当前分区使用基础模型，请检查 tiles 目录。')}
 document.head.append(element)
}
function updateTiles(){
 const close=[]
 for(let bin of bins.values()){
   const d=Math.hypot(V.x-bin.s.center.x,V.y-bin.s.center.y)-bin.s.radius
   const need=V.w<(lite?390:1150)&&d<Math.min(lite?96:compact?195:380,V.w*.8+108)
   if(need&&!bin.fine&&!bin.loading&&!bin.failed)close.push(bin)
   const use=need&&!!bin.fine
   if(use===bin.coarse.visible){bin.coarse.visible=!use;if(bin.fine)bin.fine.visible=use;shadeDirty=true}
   if(!need&&compact&&bin.fine&&d>600){bin.fine.geometry.dispose();meshes.buildings.remove(bin.fine);bin.fine=null}
 }
 close.sort((a,b)=>a.s.center.distanceToSquared(cam.position)-b.s.center.distanceToSquared(cam.position))
 for(let bin of close.slice(0,compact?2:4))stream(bin)
}
const seed=T.MathUtils.seededRandom
seed(743)
function foliageMap(){
 const c=el('canvas','');c.width=c.height=512;const g=c.getContext('2d')
 for(let j=0;j<145;j++){
  const a=seed()*6.283,r=Math.sqrt(seed())*191,cx=256+Math.cos(a)*r,cy=256+Math.sin(a)*r
  let tone=110+seed()*112
  for(let i=0;i<102;i++){
   const b=seed()*6.283,d=Math.sqrt(seed())*(30+seed()*34),l=tone+seed()*60-d*.55
   g.fillStyle='rgb('+l+' '+l+' '+l+')';g.beginPath();g.ellipse(cx+Math.cos(b)*d,cy+Math.sin(b)*d,3+seed()*8,2+seed()*4,b+.63,0,2*Math.PI);g.fill()
  }
 }
 const t=new T.CanvasTexture(c);t.anisotropy=2;return t
}
const leafMap=foliageMap()
shared.leafMap={value:leafMap}
const leafVS=`
attribute vec3 paint;
varying vec3 wp,ca,norm;
varying vec2 tex;
uniform float clock;
void main(){
 tex=uv;ca=instanceColor*paint;
 wp=(instanceMatrix*vec4(position,1.)).xyz;
 norm=normalize(normal);
 if(tex.x>=0.) wp.xy+=vec2(.064,.036)*sin(clock*1.6+wp.x*.64+wp.y*.57+wp.z*.31)*position.z;
 gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);
}`
const leafMat=new T.ShaderMaterial({side:T.DoubleSide,uniforms:shared,vertexShader:leafVS,fragmentShader:`
uniform sampler2D leafMap;uniform vec3 light;uniform float night,season,warm,mist;
varying vec2 tex;varying vec3 wp,ca,norm;
void main(){
 vec4 l=texture2D(leafMap,tex);
 bool trunk=tex.x<0.;
 if(!trunk&&l.a<.41)discard;
 vec3 v=normalize(cameraPosition-wp);
 vec3 c=ca;
 if(season>0.5&&c.r>c.g*1.12)c=vec3(.34,.52,.22);
 if(season>1.5&&season<2.5)c=mix(c,vec3(.67,.48,.21),.32);
 if(season>2.5)c*=vec3(.95,.88,.94);
 float b=clamp(.46+.54*dot(norm,light),0.,1.);
 c*=mix(vec3(.52,.63,.72),vec3(1.34,1.27,1.14),b)*(.36+min(1.,l.r/max(.02,l.a))*.85);
 c+=.105*pow(max(0.,-dot(v,light)),4.)*vec3(.9,1.,.56);
 if(trunk)c=vec3(.29,.233,.166)*(.55+b*.56);
 c=mix(c,c*vec3(1.08,.79,.61),warm);
 float dist=distance(cameraPosition,wp);
 c=mix(c,vec3(.813,.874,.92),min(.76,1.-exp(-mist*min(dist,2400.)/(1.+max(0.,cameraPosition.z)*.0032))));
 c=mix(c,c*vec3(.19,.28,.43),night);
 gl_FragColor=vec4(c,1.);
}`})
const depthLeaf=new T.ShaderMaterial({side:T.DoubleSide,uniforms:shared,vertexShader:leafVS,fragmentShader:`varying vec2 tex;uniform sampler2D leafMap;void main(){if(tex.x>=0.&&texture2D(leafMap,tex).a<.48)discard;gl_FragColor=vec4(1.);}`})
function treeShape(detail,palm=false){
 const pos=[],tex=[],norm=[],tint=[]
 function pt(p,uv,n,v){pos.push(...p);tex.push(...uv);norm.push(...n);tint.push(v,v,v)}
 function beam(a,b,r,t){
   const axis=b.clone().sub(a).normalize(),u=vec(0,1,0).cross(axis).normalize(),v=axis.clone().cross(u)
   const sides=detail?5:3
   for(let i=0;i<sides;i++){
    for(let [j,k] of [[0,0],[1,0],[1,1],[1,1],[0,1],[0,0]]){
     let h=(i+j)*6.283/sides,n=u.clone().multiplyScalar(Math.cos(h)).addScaledVector(v,Math.sin(h))
     pt((k?b:a).clone().addScaledVector(n,k?t:r),[-1,-1],n,1)
    }
   }
 }
 function tuft(c,r,h,ang,tilt,v){
  let u=vec(Math.cos(ang),Math.sin(ang),0).multiplyScalar(r)
  let w=vec(-Math.sin(ang)*Math.cos(tilt)*h,Math.cos(ang)*Math.cos(tilt)*h,Math.sin(tilt)*h*.43)
  for(let [a,b] of [[-1,-1],[1,-1],[1,1],[1,1],[-1,1],[-1,-1]]){
   let p=c.clone().addScaledVector(u,a).addScaledVector(w,b)
   pt(p,[(a+1)/2,(b+1)/2],vec(p.x,p.y,(p.z-.62)*3).normalize(),v*(b===1?1.06:.87))
  }
 }
 beam(vec(0,0,-.035),vec(.015,0,palm?.83:.57),.049,.023)
 const n=palm?12:detail?13:4
 for(let i=0;i<n;i++){
  const a=i*2.399,r=palm?.42:detail?.33+seed()*.37:.24
  const c=vec(Math.cos(a)*r,Math.sin(a)*r,palm?.83:.59+.27*(i/n))
  if(detail&&!palm&&i<8){
   let j=vec(c.x*.56,c.y*.56,.46+seed()*.07)
   beam(vec(0,0,.25+seed()*.17),j,.026,.016);beam(j,c,.016,.006)
  }
  if(palm){tuft(c,.75,.16,a,.22,.98);continue}
  let w=detail?.42+seed()*.24:1.03
  tuft(c,w,w*.88,a+1.2,1.25+seed()*.6,.87+seed()*.23)
  tuft(c,w,w,a-.37,.26+seed()*.64,.86+seed()*.23)
 }
 const g=new T.BufferGeometry()
 for(let [k,a,s] of [['position',pos,3],['normal',norm,3],['uv',tex,2],['paint',tint,3]])g.setAttribute(k,new T.Float32BufferAttribute(a,s))
 return g
}
const treeShapes=[treeShape(false),treeShape(true),treeShape(true,true)]
const groves=new Map()
for(let p of meta.planting){
 const k=[Math.floor(p[0]/300),Math.floor(p[1]/300),+(p[5]===5)].join()
 if(!groves.has(k))groves.set(k,[])
 groves.get(k).push(p)
}
function forest(list,idx){
 const o=new T.InstancedMesh(treeShapes[idx],leafMat,list.length)
 const dummy=new T.Object3D()
 list.forEach(([x,y,z,h,r,s,a,c],i)=>{
  dummy.position.set(x,y,z);dummy.scale.set(r,r,h);dummy.rotation.z=a;dummy.updateMatrix()
  o.setMatrixAt(i,dummy.matrix)
  const color=new T.Color(c).convertLinearToSRGB()
  if(s===1||s===2)color.multiplyScalar(.99)
  else {color.r*=.81;color.g*=.84;color.b*=.73}
  o.setColorAt(i,color)
 })
 o.computeBoundingSphere();o.layers.enable(1);meshes.trees.add(o)
 return o
}
const treeLOD=[]
for(let list of groves.values()){
 let o=forest(list,list[0][5]===5?2:0)
 if(list[0][5]!==5)treeLOD.push({o,list})
}
function updateGroves(){
 for(let g of treeLOD){
  let b=g.o.boundingSphere,use=!lite&&V.w<750&&Math.hypot(b.center.x-V.x,b.center.y-V.y)<(compact?230:380)
  if(use&&!g.near)g.near=forest(g.list,1)
  if(g.near)g.near.visible=use
  g.o.visible=!use
 }
}
// Floating point latitude-longitude radiance map. Rebuild only on a weather change.
const hdri=new T.DataTexture(new Uint16Array(256*128*4),256,128,T.RGBAFormat,T.HalfFloatType)
hdri.wrapS=T.RepeatWrapping;hdri.magFilter=hdri.minFilter=T.LinearFilter;shared.radianceMap={value:hdri}
function environment(warm,wet,dark){
 const pixels=hdri.image.data
 for(let j=0;j<128;j++){
  const phi=((j+.5)/128-.5)*Math.PI,cz=Math.sin(phi),r=Math.cos(phi)
  for(let i=0;i<256;i++){
   const a=((i+.5)/256-.5)*2*Math.PI
   const l=Math.max(0,r*(sun.x*Math.cos(a)+sun.y*Math.sin(a))+cz*sun.z)
   const glow=(1-wet*.64)*(8*Math.pow(l,620)+.48*Math.pow(l,22))
   const u=Math.max(0,cz)**.58
   const value=cz<0?[.077,.112,.072]:[.83-.67*u+glow,.89-.46*u+glow*(.92-.26*warm),.98-.22*u+glow*(.74-.41*warm)]
   for(let k=0;k<3;k++)pixels[(j*256+i)*4+k]=T.DataUtils.toHalfFloat(value[k]*(1-.86*dark))
   pixels[(j*256+i)*4+3]=15360
  }
 }
 hdri.needsUpdate=true
}
const flakes=[],fall=[]
for(const [x,y,z,h,r,kind] of meta.planting){
 if(kind!==1&&kind!==2)continue
 for(let i=0;i<(compact?6:13);i++){
  const u=seed()*Math.PI*2
  flakes.push(x+r*.84*Math.cos(u),y+r*.84*Math.sin(u),z+.36)
  fall.push(seed(),h*(.46+seed()*.19),kind)
 }
}
const petalsGeo=new T.BufferGeometry()
petalsGeo.setAttribute('position',new T.Float32BufferAttribute(flakes,3))
petalsGeo.setAttribute('fall',new T.Float32BufferAttribute(fall,3))
const petals=new T.Points(petalsGeo,new T.ShaderMaterial({uniforms:shared,transparent:true,depthWrite:false,
 vertexShader:`attribute vec3 fall;uniform float clock;varying vec2 v;
 void main(){float a=fract(fall.x+clock*(.095+.038*fall.x));
 vec3 q=position+vec3(sin(clock*.83+fall.x*32.)*.68+a*1.4,cos(clock+fall.x*38.)*.37,(1.-a)*fall.y);
 vec4 p=modelViewMatrix*vec4(q,1.);gl_Position=projectionMatrix*p;
 gl_PointSize=clamp(75./max(1.,-p.z),1.,7.);v=vec2(fall.z,(1.-smoothstep(45.,155.,-p.z))*smoothstep(0.,.14,a)*(1.-smoothstep(.85,1.,a)));}`,
 fragmentShader:`varying vec2 v;void main(){vec2 t=gl_PointCoord-.5;if(length(t*vec2(1.,1.6))>.49)discard;gl_FragColor=vec4(v.x<1.5?vec3(1.,.74,.8):vec3(1.,.8,.28),v.y*.86);}`}))
petals.frustumCulled=false;scene.add(petals)
const waterCam=new T.PerspectiveCamera(),reflection=new T.WebGLRenderTarget(compact?384:832,compact?288:512)
const emptyMirror=shared.mirror.value
function reflectLake(){
 shared.mirrorOn.value=0
 if(lite||!meshes.water.visible||Math.hypot(V.x+732,V.y+324)>275||V.w>760||cam.position.z<7.41)return
 const hidden=all.filter(m=>m.visible&&!['buildings','city','trees'].includes(m.name))
 hidden.forEach(m=>m.visible=false)
 waterCam.copy(cam)
 const aim=cam.getWorldDirection(vec()).add(cam.position)
 aim.z=14.48-aim.z;waterCam.position.z=14.48-cam.position.z;waterCam.up.z=-1
 waterCam.lookAt(aim);waterCam.updateMatrixWorld()
 shared.mirror.value=emptyMirror
 rd.setRenderTarget(reflection);rd.render(scene,waterCam);rd.setRenderTarget(null)
 shared.mirrorM.value.multiplyMatrices(waterCam.projectionMatrix,waterCam.matrixWorldInverse)
 shared.mirror.value=reflection.texture;shared.mirrorOn.value=1
 hidden.forEach(m=>m.visible=true)
}
function renderWorld(now){
 shared.clock.value=now*.001
 petals.visible=!lite&&V.w<455&&shared.season.value===0&&shared.night.value<.5&&meshes.trees.visible
 updateTiles();updateGroves()
 if(shadeDirty){
  // Render opaque then alpha-tested foliage into one depth target.
  const was=meshes.trees.visible
  meshes.trees.visible=false;shadows();meshes.trees.visible=was
  if(was){
   const hide=all.filter(o=>o!==meshes.trees&&o.visible)
   hide.forEach(o=>o.visible=false)
   scene.overrideMaterial=depthLeaf;rd.autoClear=false;rd.setRenderTarget(sm);rd.render(scene,lightCam)
   rd.setRenderTarget(null);rd.autoClear=true;scene.overrideMaterial=null;hide.forEach(o=>o.visible=true)
  }
 }
 reflectLake()
}
