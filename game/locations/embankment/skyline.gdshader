shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
uniform sampler2D panorama : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
varying vec3 vertex_position;

void vertex() {
	vertex_position = VERTEX;
}

float stars(vec2 p) {
	vec2 cell = floor(p);
	vec3 seed = fract(vec3(cell.xyx)*vec3(.1031,.1030,.0973));
	seed += dot(seed,seed.yzx+33.33);
	vec3 rnd = fract((seed.xxy+seed.yzz)*seed.zyx);
	vec2 d = fract(p)-(.12+.76*rnd.xy);
	return exp(-dot(d,d)*730.) * smoothstep(.958,1.,rnd.z);
}

void fragment() {
	vec3 d = normalize(vertex_position);
	vec2 q = d.xz/(1.+d.y);
	float depth = clamp(d.y,0.,1.);
	vec3 night = mix(vec3(.00085,.0027,.061),vec3(.00085,.0014,.014),depth);
	night += vec3(.32,.43,.61)*smoothstep(.33,.56,d.y)*(stars(q*56.)+.52*stars(q*85.));
	vec3 city = texture(panorama,UV).rgb;
	vec3 next = texture(panorama,UV+vec2(.86,0.)).rgb;
	city = mix(next,city,smoothstep(.0,.14,UV.x));
	ALBEDO = mix(night,city*vec3(.41,.36,.51)+city*city*city*.48,smoothstep(0.,.16,UV.y));
}
