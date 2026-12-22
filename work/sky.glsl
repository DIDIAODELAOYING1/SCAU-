varying vec3 dir;
uniform vec3 light;
uniform float clock,warm,wet,night;
float hash(vec2 x){vec3 p=fract(x.xyx*vec3(.1031,.103,.0973));p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
float cloud(vec2 u){vec2 p=floor(u),q=fract(u);q=q*q*(3.-2.*q);return mix(mix(hash(p),hash(p+vec2(1,0)),q.x),mix(hash(p+vec2(0,1)),hash(p+1.),q.x),q.y);}
void main(){
 vec3 d=normalize(dir);float h=max(d.z,0.),s=max(0.,dot(light,d));
 vec3 sky=mix(vec3(.904,.923,.92),vec3(.255,.57,.814),1.-exp(-3.9*h));
 sky=mix(sky,mix(vec3(1.,.741,.48),vec3(.35,.46,.674),smoothstep(0.,.58,h)),warm);
 sky=mix(sky,vec3(.78,.83,.85),wet*.38);
 vec2 uv=d.xy/(h+.065)*1.32+clock*.003;
 float n=.59*cloud(uv)+.25*cloud(uv*2.44)+.11*cloud(uv*5.6)+.05*cloud(uv*18.);
 sky=mix(sky,vec3(1.,.99,.955),smoothstep(.51,.76,n)*smoothstep(.01,.22,h)*.85);
 sky+=vec3(1.,.77,.46)*(.2*pow(s,14.)+.55*pow(s,350.)+smoothstep(.99986,.99999,s));
 sky=mix(sky,vec3(.76,.817,.79),smoothstep(.01,.18,-d.z));
 gl_FragColor=vec4(mix(sky,mix(vec3(.12,.20,.316),vec3(.017,.042,.108),smoothstep(.01,.54,h)),night),1.);
}
