shader_type canvas_item;
render_mode unshaded;
uniform float phase;
float lump(vec2 p, float t) {
	float y = p.y;
	float center = sin(y*7.0 + t*8.0) * 0.09 + sin(17.0*y - t*11.0)*0.024;
	return abs(p.x + center) + 0.038*sin(y*38.0 + p.x*15.0) + 0.025*sin(y*57.0 - p.x*31.0);
}
void fragment() {
	vec2 p = UV;
	float t = phase;
	float x = (p.x-0.5)*1.78;
	float wave = sin(15.0*x + t*3.0)*0.075 + cos(29.0*x)*0.04;
	float y = p.y + wave;
	float spread = smoothstep(0.0,0.28,t) * (1.0-smoothstep(0.28,1.0,t));
	float wide = (1.0-p.y)*0.5 + 0.15;
	float d = lump(vec2(x,p.y),t) - spread*wide;
	float l = lump(vec2(x+0.38-p.y*0.16,p.y+1.6),t) - spread*wide*0.47;
	float r = lump(vec2(x-0.52+p.y*0.26,p.y-3.1),t) - spread*wide*0.53;
	d = min(d, min(l,r));
	d = max(d, max(1.0-t*5.2-y, y-1.6+t*1.86));
	float fill = 1.0 - smoothstep(0.0,0.005,d);
	vec3 color = mix(vec3(0.01,0.30,1.0),vec3(0.33,0.92,1.0),step(-0.057,d));
	color = mix(color,vec3(0.72,1.0,1.0),step(0.26,-d+y*0.1));
	COLOR = vec4(color,fill * smoothstep(0.0,0.09,t) * (1.0-smoothstep(0.65,0.94,t)));
}
