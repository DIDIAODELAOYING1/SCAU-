#version 430
#ifdef VTX
layout(location=0) in vec3 pos;
uniform mat4 proj;
#ifndef SHADOW
layout(location=1) in vec4 rgba;
out vec3 wp, alb;
flat out int kind;
#endif
void main(){
    gl_Position=proj*vec4(pos,1);
#ifndef SHADOW
    wp=pos;
    alb=rgba.rgb;
    kind=int(rgba.a*255.+.5);
#endif
}
#else
#ifdef SHADOW
void main(){}
#else
in vec3 wp,alb;
flat in int kind;
uniform sampler2DShadow closemap,fullmap;
uniform sampler2D contact;
uniform mat4 detail,wide;
uniform vec3 sun,eye;
uniform float t,width;
layout(location=0) out vec4 col;
layout(location=1) out vec2 normal;
const vec2 disk[8]=vec2[](vec2(.14,.11),vec2(-.40,.22),vec2(.095,-.47),vec2(.35,.58),vec2(-.69,-.27),vec2(.82,-.24),vec2(-.43,.8),vec2(-.35,-.83));
float shade(sampler2DShadow tex,vec3 q,vec3 n,float dotl,float res){
    float bias=(.017+1.10*res*sqrt(max(0.,1.-dotl*dotl))/max(dotl,.18));
    q.z-=bias/5400.;
    float a=0.;
    vec2 m=vec2(1.)/textureSize(tex,0);
    for(int i=0;i<8;++i) a+=texture(tex,q+vec3(disk[i]*1.47*m,0));
    return a*.125;
}
vec2 enc(vec3 n){
   n/=abs(n.x)+abs(n.y)+abs(n.z);
   return n.z>=0.?n.xy:(1.-abs(n.yx))*mix(vec2(-1),vec2(1),greaterThanEqual(n.xy,vec2(0)));
}
void main(){
   vec3 n=normalize(cross(dFdx(wp),dFdy(wp)));
   float d=dot(n,sun),nd=max(d,0.);
   vec4 p=vec4(wp+n*(.018+.172*sqrt(max(0.,1.-nd*nd))),1.);
   vec3 q=(detail*p).xyz*.5+.5;
   float blend=smoothstep(.469,.498,max(abs(q.x-.5),abs(q.y-.5)));
   float lit=0.;
   if(d>0.) {
      if(blend<1.) lit=(1.-blend)*shade(closemap,q,n,nd,.175);
      if(blend>0.) lit+=blend*shade(fullmap,(wide*p).xyz*.5+.5,n,nd,.59);
   }
   float ao=kind==1 ? texture(contact,vec2(.5)+wp.xy/vec2(4320,2640)).r:1.;
   vec3 V=normalize(eye-wp);
   vec3 c=alb;
   vec3 skylight=mix(vec3(.385,.395,.423),vec3(.630,.706,.82),n.z*.5+.5);
   skylight+=vec3(.056,.043,.015)*max(0.,-n.z);
   vec3 direct=vec3(.655,.547,.383)*nd*lit;
   if(kind==2){
      float u=wp.x*.47+wp.y*.31+t*.69;
      float w=sin(3.14*wp.y+.8*sin(u)+.72*t)+.47*sin(wp.x*.84+wp.y*7.55+t*1.18);
      vec3 wn=normalize(vec3(.019*cos(3.5*u),.035*w,1.));
      float s=pow(max(0.,dot(wn,normalize(sun+V))),260.);
      float fr=pow(1.-abs(dot(wn,V)),3.);
      c=mix(c*vec3(.73,.953,.99),vec3(.78,.92,.95),.059+fr*.74);
      c+=vec3(.76,.77,.65)*s*lit+.018*w;
   }
   if(kind==3){
      skylight+=vec3(.046,.066,.012);
      direct*=vec3(1.05,1.04,.94);
      c*=vec3(.98,1.,.947);
   }
   if(kind==4 && abs(n.z)<.2 && c.b>c.r+.075 && c.g>.32 && c.r<.56){
      c=mix(c,vec3(.60,.795,.87),.14+.38*pow(1.-clamp(dot(n,V),0.,1.),3.));
      c+=.043*clamp((wp.z-9.)/24.,0.,1.);
   }
   vec3 base=c*(skylight+direct)*mix(.36,1.,ao);
   float range=length(eye-wp);
   float haze=1.-exp(-max(range-width*.9,0.)*.00052);
   haze*=1.-.96*smoothstep(350.,3000.,width);
   vec3 mist=mix(vec3(.91,.93,.883),vec3(.83,.88,.84),smoothstep(30.,490.,width));
   col=vec4(mix(base,mist,haze),1.);
   normal=enc(n);
}
#endif
#endif
