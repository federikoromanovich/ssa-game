shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
uniform sampler2D reflected : source_color, filter_linear, repeat_disable;
varying vec3 p;
varying vec3 eye;

void vertex() {
	p = VERTEX;
	eye = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD,1.0)).xyz;
}

float hash(vec2 v) {
	vec3 t = fract(v.xyx * vec3(.1031,.1030,.0973));
	t += dot(t,t.yzx+33.33);
	return fract((t.x+t.y)*t.z);
}
float noise(vec2 v) {
	vec2 a = floor(v);
	vec2 f = fract(v);
	f = f*f*(3.0-2.0*f);
	return mix(mix(hash(a),hash(a+vec2(1.,0.)),f.x),
	           mix(hash(a+vec2(0.,1.)),hash(a+vec2(1.)),f.x),f.y)-.5;
}
void fragment() {
	vec2 uv = vec2(SCREEN_UV.x,1.0-SCREEN_UV.y);
	vec2 q = p.xz;
	float distance_fade = clamp(14./length(eye-p),.0,1.0);
	vec3 view = normalize(eye-p);
	float t = TIME*.55;
	float swell = noise(q*vec2(.85,3.8)+vec2(t*.3,t*.62));
	float ripple = noise(q*vec2(2.5,12.)+vec2(-t,.15-t*1.5)+swell);
	float detail = noise(q*vec2(10.,27.0)+vec2(t,t*.2));
	float wave = swell*.58+(ripple*.57+detail*.26)*distance_fade;
	vec2 shift = vec2((swell-ripple)*.018, wave*.072)*(.21+.79*distance_fade);
	vec2 sample_uv = clamp(uv+shift,vec2(.002),vec2(.998));
	vec3 reflection = texture(reflected,sample_uv).rgb*.54 +
	                  texture(reflected,sample_uv+vec2(.002,.003)).rgb*.23 +
	                  texture(reflected,sample_uv-vec2(.002,.003)).rgb*.23;
	vec3 deep = vec3(.006,.026,.065) + wave*vec3(.019,.046,.09);
	float shine = pow(1.0-clamp(view.y,0.,1.),2.);
	vec3 color = deep*.59 + reflection*(.19+.26*shine);
	// The reflected viewport has already been tone mapped. Restore bright
	// bronze and silver pinpoints before the final scene's glow pass.
	color += reflection*reflection*reflection*vec3(1.25,.64,.26);
	color += smoothstep(.47,.67,wave)*vec3(.05,.08,.13);
	ALBEDO = color;
}
