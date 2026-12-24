shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D parquet : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 p;
varying vec3 eye;
void vertex() {
	p = VERTEX;
	eye = (inverse(MODEL_MATRIX)*vec4(CAMERA_POSITION_WORLD,1.)).xyz;
}
float grounding(vec2 delta,vec2 half_extent) {
	vec2 gap = max(abs(delta)-half_extent,vec2(0.));
	float d = length(gap);
	return .40+.43*smoothstep(.00,.3,d)+.17*smoothstep(.0,.68,d);
}
void fragment() {
	vec3 wood = texture(parquet,UV).rgb;
	vec3 grain = texture(orm,UV).rgb;
	vec3 bump = texture(normal_tex,UV).rgb;
	float ao = COLOR.r*grain.r;
	ao *= grounding(p.xz-vec2(-4.44,-1.62),vec2(.17,.135));
	ao *= grounding(p.xz-vec2(2.16,-.851),vec2(.21,.11));
	ao *= grounding(vec2(abs(p.x-1.15)-1.05,p.z+1.52),vec2(.345,.273));
	ao *= mix(.47,1.,smoothstep(.0,.57,p.z+3.2));
	vec3 ray = normalize(p-eye);
	ray.y *= -1.;
	float d = (8.-p.x)/max(.001,ray.x);
	vec2 window = p.zy+d*ray.zy+(bump.rg-.5)*.8;
	float edge = min(7.-abs(window.x),1.81-abs(window.y-2.25));
	float pane = smoothstep(-.4,.4,edge)*smoothstep(.02,.23,abs(mod(window.x+.875,1.75)-.875));
	float gloss = clamp(.56-grain.g,.04,.5);
	ALBEDO = wood*ao*.86;
	NORMAL_MAP = bump;
	NORMAL_MAP_DEPTH = .60;
	SPECULAR = .54;
	ROUGHNESS = max(.26,grain.g);
	EMISSION = ao*vec3(.62,.8,1.)*gloss*pane*.78;
}
