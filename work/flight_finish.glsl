#version 430
#ifdef VTX
out vec2 uv;
void main(){vec2 u=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(u*2.-1.,0.,1.);uv=vec2(u.x,1.-u.y);}
#else
in vec2 uv;
layout(location=0) out vec4 result;
uniform sampler2D source,title;
uniform float opacity,offset;
void main(){
 vec3 c=texture(source,uv).rgb;
 vec2 size=vec2(textureSize(source,0))/vec2(textureSize(title,0));
 vec2 at=vec2(uv.x*size.x,1.-(uv.y+offset)*size.y);
 vec4 ink=texture(title,at).rgba;
 float r=length((uv-vec2(.01,.023))*vec2(1.08,1.65));
 float shade=(1.-smoothstep(.08,.89,r))*(1.-smoothstep(.025,.395,uv.y));
 c=mix(c,vec3(.005,.083,.068),.855*shade*opacity);
 result=vec4(mix(c,ink.rgb,ink.a*opacity),1.);
}
#endif
