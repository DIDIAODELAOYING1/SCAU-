#version 430
// Convert the rendered, captioned RGB frame to limited-range BT.709 NV12.
layout(local_size_x=16,local_size_y=8) in;
layout(binding=0) uniform sampler2D image;
layout(r8,binding=0) uniform writeonly image2D packedYUV;
void main(){
    ivec2 p=ivec2(gl_GlobalInvocationID.xy)*2;
    ivec2 wh=textureSize(image,0);
    if(any(greaterThanEqual(p,wh)))return;
    const vec3 luma=vec3(.2126,.7152,.0722);
    vec3 csum=vec3(0.);
    for(int y=0;y<2;y++)
    for(int x=0;x<2;x++){
        ivec2 u=p+ivec2(x,y);
        vec3 c=texelFetch(image,u,0).rgb;
        csum+=c;
        imageStore(packedYUV,u,vec4((16.+219.*dot(c,luma))/255.));
    }
    vec3 rgb=csum*.25;
    float y=dot(luma,rgb);
    ivec2 dst=ivec2(p.x,wh.y+p.y/2);
    imageStore(packedYUV,dst,vec4((128.+112.*(rgb.b-y)/.9278)/255.));
    imageStore(packedYUV,dst+ivec2(1,0),vec4((128.+112.*(rgb.r-y)/.7874)/255.));
}
