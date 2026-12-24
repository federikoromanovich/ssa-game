shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

uniform sampler2D parquet : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D orm : filter_linear_mipmap_anisotropic, repeat_disable;
varying vec3 local_position;
varying vec3 eye;

void vertex() {
	local_position = VERTEX;
	eye = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
}

// Trace a ray to the four openings so the mullions stay visible on the varnish.
float skylight(vec3 p, vec3 ray, float polish) {
	if (ray.x > -0.02) {
		return 0.0;
	}
	float dist = (-4.105 - p.x) / ray.x;
	vec2 q = p.zy + ray.zy * dist;
	float blur = 0.04 + dist * 0.023;
	float edge = min(4.79 - abs(q.x), 1.59 - abs(q.y - 3.28));
	float jamb = abs(mod(q.x + 1.2, 2.4) - 1.2) - 0.25;
	float panes = smoothstep(-blur, blur, min(jamb, edge));
	float dz = abs(mod(q.x, 2.4) - 1.2);
	vec2 bar = abs(vec2(dz, q.y - 3.33)) - vec2(0.32, 0.555);
	float frame = 1.0 - smoothstep(0.0, blur, min(abs(bar.x),abs(bar.y)));
	return panes * (1.0 - 0.37 * frame) * (0.13 + polish * 0.21);
}

void fragment() {
	vec3 wood = texture(parquet, UV).rgb;
	vec2 finish = texture(orm, UV).rg;
	vec3 ray = normalize(local_position - eye);
	ray.y *= -1.0;
	float gloss = clamp((0.42 - finish.g) * 4.0, 0.0, 1.0);
	float fresnel = 0.48 + 1.1 * pow(1.0 - clamp(ray.y, 0.0, 1.0), 3.0);
	ALBEDO = wood * COLOR.rgb * 0.9;
	ROUGHNESS = finish.g * 0.87;
	SPECULAR = 0.65;
	AO = finish.r;
	EMISSION = vec3(0.72, 0.88, 1.0) * skylight(local_position, ray, gloss) * fresnel * COLOR.rgb;
}
