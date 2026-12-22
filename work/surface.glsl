varying vec3 wp,albedo,info;
uniform float size,night,heat,picked,fade,showAO,clock,warm,wet,mist,exposure,mirrorOn;
uniform vec3 light;uniform sampler2D shade,ao,glow,atlas0,atlas1,atlas2,mirror;uniform mat4 sunMatrix,mirrorM;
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
vec3 aces(vec3 c){return clamp(c*(2.51*c+.03)/(c*(2.43*c+.59)+.14),0.,1.);}
uniform sampler2D radianceMap;
vec3 env(vec3 d){
 return texture2D(radianceMap,vec2(atan(d.y,d.x)*.159154943+.5,asin(clamp(d.z,-1.,1.))*.318309886+.5)).rgb;
}
void main(){
 vec3 n=normalize(cross(dFdx(wp),dFdy(wp))),c=albedo;
 vec3 V=normalize(cameraPosition-wp);
 float dist=distance(cameraPosition,wp);
 float b=max(0.,dot(n,light)),lit=shadow(wp,(.26+1.6*sqrt(max(0.,1.-b*b))/max(b,.14))*fade);
 float layer=floor(info.z+.5);
 bool lake=layer==2.&&c.b>c.r,road=layer==5.&&c.r<.8,building=layer==0.;
 bool grass=(layer>=6.&&layer<8.&&c.g>c.r+.025&&c.g>c.b+.065);
 bool glass=building&&c.b>c.r+.05&&abs(c.b-c.g)<.118&&c.r<.61&&abs(n.z)<.45;
 bool roof=building&&c.g>c.r+.082&&c.b<c.g+.025&&abs(n.z)>.19;
 bool brick=building&&c.r>c.g*1.29&&c.r>.45&&c.g<.667;
 float k=lake?10.:grass?11.:road?5.:glass?9.:brick?0.:roof?1.:layer==7.?6.:layer==5.?4.:3.;
 float rough=glass?.17:.74,metal=0.,occ=1.;
 vec3 axis=abs(n.z)>.65?vec3(1.,0.,0.):normalize(vec3(n.y,-n.x,0.));
 vec3 other=cross(n,axis);
 vec2 uv=vec2(dot(wp,axis),dot(wp,other))/2.88;
 if(lake)uv=wp.xy/6.5+vec2(.04,-.018)*clock;
 // Keep the whole filtering footprint within one atlas cell, even at grazing angles.
 vec2 dx=dFdx(uv),dy=dFdy(uv);
 float maxGrad=max(length(dx),length(dy));
 float scale=min(1.,.12/max(.00001,maxGrad));
 vec2 gradX=dx*scale*.25,gradY=dy*scale*.25;
 float pad=clamp(.003+1.35*maxGrad,.006,.18);
 vec2 localUV=clamp(fract(uv),vec2(pad),vec2(1.-pad));
 vec2 tile=(vec2(mod(k,4.),floor(k/4.))+localUV)*.25;
 float nearMix=1.-smoothstep(138.,370.,dist);
 if(dist<370.){
  vec3 orm=textureGrad(atlas2,tile,gradX,gradY).rgb;
  vec3 normal=textureGrad(atlas1,tile,gradX,gradY).xyz*2.-1.;
  occ=mix(1.,orm.r,nearMix);rough=mix(rough,orm.g,nearMix);metal=orm.b;
  c*=mix(1.,textureGrad(atlas0,tile,gradX,gradY).r*1.21,nearMix);
  n=normalize(n+(normal.x*axis-normal.y*other)*nearMix*(lake?1.35:.58));
 }
 if(road)c*=vec3(.57,.59,.63);
 if(grass){
  float u=sin(wp.x*.071+sin(.12*wp.y))*.052+.035*sin(wp.y*.16+wp.x*.039);
  c*=vec3(.63,.731,.60)+u+.025*sin(wp.x*.31+wp.y*.09+sin(wp.y*.8));
 }
 if(roof)c*=vec3(.82,.9,.96);
 if(layer==4.)c*=vec3(.862,.881,.89);
 if(lake){
  n=normalize(vec3(.025*sin(wp.y*7.+clock+sin(wp.x)),.035*cos(wp.x*1.8+wp.y*4.1+clock*1.2),1.)+n*.22);
  c=mix(vec3(.121,.314,.295),c,.17);rough=.165;
 }
 if(glass)c*=vec3(.69,.83,.907);
 if(info.x>0.&&heat>.5)c=mix(vec3(1.,.884,.56),vec3(.72,.18,.12),clamp((info.y-5.)/34.,0.,1.));
 vec2 coord=wp.xy/vec2(4320.,2640.)+.5;
 if(layer>0.&&layer!=4.)occ*=mix(1.,texture2D(ao,coord).r,showAO);
 float rain=wet*max(0.,n.z);rough=clamp(rough*(1.-rain*.59),.09,.97);
 c*=1.-rain*.19;
 vec3 H=normalize(V+light);
 float NdotV=max(.001,dot(n,V)),nl=max(.0,dot(n,light)),nh=max(.0,dot(n,H)),vh=max(.0,dot(V,H));
 float a2=pow(rough,4.),D=a2/(3.14159*pow(nh*nh*(a2-1.)+1.,2.));
 float g=pow(rough+1.,2.)*.125;
 vec3 linear=pow(max(c,vec3(0.)),vec3(2.2));
 vec3 F0=mix(vec3(.04),linear,metal),F=F0+(1.-F0)*pow(1.-vh,5.);
 vec3 spec=D*F/(4.*(NdotV*(1.-g)+g)*(nl*(1.-g)+g));
 vec3 amb=mix(vec3(.162,.174,.19),vec3(.41,.483,.56),n.z*.5+.5);
 vec3 sun=mix(vec3(1.,.954,.842),vec3(1.19,.658,.311),warm)*(1.-wet*.32);
 vec3 radiance=(linear*(amb*occ+sun*nl*lit*.91)+sun*min(spec,vec3(4.))*nl*lit*.54)*exposure;
 vec3 R=reflect(-V,n);
 float fr=pow(1.-NdotV,4.);
 radiance+=env(R)*(.024+fr*.18)*(1.-rough);
 if(lake||glass){
   vec3 reflected=env(R);
   if(lake&&mirrorOn>.5&&distance(wp.xy,vec2(-730.,-315.))<130.){
    vec4 q=mirrorM*vec4(wp,1.);vec2 s=q.xy/q.w*.5+.5+n.xy*.29;
    if(min(min(s.x,s.y),min(1.-s.x,1.-s.y))>.002)reflected=pow(texture2D(mirror,s).rgb,vec3(2.2));
   }
   radiance=mix(radiance,reflected,(lake?.095:.12)+fr*.54);
 }
 vec3 base=pow(aces(radiance*.741),vec3(.45455));
 if(night>.0){
  vec3 dusk=base*vec3(.23,.34,.51)+vec3(.014,.031,.061);
  float pool=texture2D(glow,coord).r;
  dusk+=vec3(.59,.29,.08)*pool;
  if(albedo.r>.995&&abs(albedo.g-.87)<.02&&abs(albedo.b-.54)<.025)dusk=vec3(1.,.87,.5);
  if(glass&&heat<.5){
   float ran=fract(sin(dot(floor(wp/vec3(4.,4.,3.6)),vec3(1.22,3.54,12.13)))*1301.65);
   if(ran>.48)dusk=mix(vec3(.91,.58,.27),vec3(1.,.88,.62),ran);
  }
  base=mix(base,dusk,night);
 }
 if(abs(info.x-picked)<.25)base=mix(base,vec3(1.,.79,.31),.055);
 vec3 air=mix(mix(vec3(.827,.89,.945),vec3(.97,.788,.58),warm),vec3(.103,.175,.286),night);
 base=mix(base,air,min(.76,1.-exp(-mist*min(dist,2400.)/(1.+max(0.,cameraPosition.z)*.0032))));
 gl_FragColor=vec4(base,1.);
}
