#version 430
#ifdef VTX
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.-1.,0.,1.);
}
#else
in vec2 uv;
layout(location=0) out vec4 frag;
uniform sampler2D rgb,zbuf,norms,plinth;
uniform vec2 scale,depthAB;
uniform vec3 eye;
uniform mat3 rot;
uniform float width,focus,weight;
vec3 dec(vec2 v){
    vec3 n=vec3(v,1.-abs(v.x)-abs(v.y));
    n.xy+=mix(vec2(1.),vec2(-1.),greaterThanEqual(n.xy,vec2(0)))*max(-n.z,0.);
    return normalize(n);
}
float zAt(vec2 u){
    float d=texture(zbuf,u).r;
    return depthAB.y/(d*2.-1.+depthAB.x);
}
vec3 camPoint(vec2 u,float z){return vec3((u*2.-1.)*scale,-1.)*z;}
const vec2 k[12]=vec2[](vec2(.984,.18),vec2(-.849,.53),vec2(.26,-.966),vec2(.487,.873),vec2(-.95,-.312),vec2(.911,-.41),vec2(-.327,.945),vec2(-.43,-.903),vec2(.93,.37),vec2(-.96,.266),vec2(.55,-.835),vec2(.17,.985));
float occlusion(vec3 origin,vec3 n){
    float z=-origin.z;
    float radius=min(17.,2.8+.018*z);
    float size=min(.049,.5*radius/(z*scale.x));
    float occ=0.;
    for(int i=0;i<12;i++){
        float r=(float(i)+1.)/12.;
        vec2 q=uv+size*vec2(1.,1.77778)*k[i]*(.06+.94*r*r);
        vec3 delta=camPoint(q,zAt(q))-origin;
        float distance2=dot(delta,delta);
        float a=(dot(delta,n)-.025)*inversesqrt(.00001+distance2)-.075;
        occ+=max(0.,a)*max(0.,1.-distance2/(radius*radius));
    }
    return max(.52,1.-occ*.103);
}
void main(){
    vec2 res=textureSize(rgb,0);
    float z=zAt(uv);
    vec3 cp=camPoint(uv,z);
    vec3 p=eye+transpose(rot)*cp;
    vec3 c=texture(rgb,uv).rgb;
    if(texture(zbuf,uv).r>.9999999) {
        vec3 world=transpose(rot)*cp;
        vec3 floorPt=eye-world*((eye.z+72.)/world.z);
        float f=(world.z>=0.||abs(floorPt.x)>2160.||abs(floorPt.y)>1320.)?0.:textureLod(plinth,(floorPt.xy-vec2(37.,-32.))/vec2(4320,2640)+.5,0.).r;
        vec3 horizon=vec3(.968,.947,.879);
        vec3 sky=mix(horizon,vec3(.60,.791,.87),smoothstep(-.045,.21,world.z/z));
        vec3 base=mix(vec3(.79,.856,.826),horizon,smoothstep(-.85,-.02,world.z/z));
        c=mix(base,sky,smoothstep(-.055,.01,world.z/z))-vec3(.315,.28,.25)*f;
    }else{
        vec3 n=rot*dec(texture(norms,uv).xy);
        float occ=occlusion(cp,n);
        // Defocus grows with relative distance in front of and behind the subject plane.
        float blur=smoothstep(.16,1.56,abs(1.-focus/z));
        blur+=.82*smoothstep(1.47,4.,z/focus);
        float rad=blur*2.9*(res.y/1080.);
        if(rad>.24){
            vec3 sum=c*2.;
            for(int i=0;i<12;i++)sum+=texture(rgb,uv+rad*k[i]*(.43+float(i%4)*.18)/res).rgb;
            c=sum/14.;
        }
        c*=mix(occ,1.,.23*clamp(blur,0.,1.));
    }
    float l=dot(c,vec3(.2126,.7152,.0722));
    c=mix(vec3(l),c,1.052);
    c=(c-.43)*1.045+.438;
    c+=vec3(.018,.028,.048)*(1.-smoothstep(.014,.568,l));
    c*=1.-.245*dot(uv-.5,uv-.5);
    c=clamp(c,.0,1.);
    frag=vec4(c,1.)*weight;
}
#endif
