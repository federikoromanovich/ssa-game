shader_type spatial;
render_mode unshaded, fog_disabled;

uniform sampler2D larch : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D fibers : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 point;
varying vec3 eye;

void vertex() {
	point = VERTEX;
	eye = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD,1.0)).xyz;
}

// Treat each lamp as a small area source. Broad and narrow lobes follow the
// view direction and split into streaks along the raised rings of the wood.
vec3 sheen(vec2 source, float height, vec2 facing, vec2 slope, float gloss,
           vec3 ray, vec3 base, vec3 light_tint) {
	vec2 offset = source - point.xz;
	float r2 = dot(offset,offset);
	float dist = sqrt(r2 + height*height);
	vec3 to_light = vec3(offset.x,height,offset.y) / dist;
	vec3 half_way = normalize(to_light + ray);
	vec2 h = half_way.xz - slope;
	float longitudinal = dot(h,facing);
	float spread = dot(h,h) - 0.953*longitudinal*longitudinal;
	float flash = exp2(-spread*(89.0+94.0*gloss))*2.05 +
		          exp2(-spread*24.0)*0.31;
	float diffuse = 1.0/(0.6+r2);
	float fade = 1.0/(1.0+.135*r2);
	return light_tint*(base*diffuse*1.77 + flash*fade*(0.09+gloss));
}

float shadow(vec2 delta) {
	vec2 edge = abs(delta)-vec2(.255,.967);
	float dist = length(max(edge,0.));
	float seat = smoothstep(.02,.65,dist);
	vec2 legs = abs(delta)-vec2(.198,.797);
	return (.46+.54*seat)*(.28+.72*smoothstep(.03,.24,length(legs)));
}

void fragment() {
	float shade = shadow(point.xz-vec2(2.76,14.)) *
	              shadow(point.xz-vec2(-2.76,-1.25)) *
	              shadow(point.xz-vec2(2.76,-15.));
	vec3 base = texture(larch,UV).rgb;
	vec2 orm = texture(grain,UV).rg;
	vec2 n = texture(fibers,UV).rg*2.0-1.0;
	vec3 ray = normalize(eye-point);
	vec2 facing = ray.xz/max(length(ray.xz),.001);
	float gloss = clamp(1.0 - orm.g * 1.68,0.04,1.0);
	vec2 slope = n * vec2(1.39,1.15);
	float fresnel = pow(1.0-clamp(ray.y,0.,1.),3.);
	vec3 light = base*vec3(.036,.078,.194) + vec3(.007,.018,.062)
	             *(.24+gloss)*(.36+fresnel*.87+.26*slope.x);
	float start = clamp(round(point.z*.2),-4.,4.)*5.;
	for (int k=-1; k<=1; k++) {
		float z = start + float(k)*5.;
		float weight = 1.0-smoothstep(5.,7.5,abs(point.z-z));
		light += weight*sheen(vec2(-3.49,z),1.04,facing,slope,gloss,ray,base,
		               vec3(1.19,.359,.049));
		vec2 pool_pos = point.xz - vec2(-3.32,z);
		light += exp2(-dot(pool_pos,pool_pos)*1.44) * base * vec3(2.6,.68,.039);
	}
	float street = clamp(point.z*.1,-2.,2.);
	float first = floor(street)*10.;
	vec3 right_light = vec3(.054,.041,.039);
	light += mix(sheen(vec2(3.78,first),3.34,facing,slope,gloss,ray,base,right_light),
	             sheen(vec2(3.78,first+10.),3.34,facing,slope,gloss,ray,base,right_light),
	             smoothstep(0.,1.,fract(street)));
	float pool = distance(vec2(3.39,round(point.z*.2)*5.),point.xz);
	light += vec3(.125,.046,.017)*base/(.17+pool*pool);
	ALBEDO = light*COLOR.rgb*orm.x*shade;
}
