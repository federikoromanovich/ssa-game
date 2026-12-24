shader_type spatial;
render_mode cull_disabled;

uniform sampler2D skin_map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D detail_map : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D roughness_map : filter_linear_mipmap_anisotropic;
uniform float detail_strength = 0.5;
uniform float roughness_scale = 0.88;
uniform float blink : hint_range(0.0, 1.0);
uniform float smile : hint_range(0.0, 1.0);
uniform float jaw : hint_range(0.0, 1.0);
uniform float brow : hint_range(-1.0, 1.0);
uniform vec2 gaze;

// Coordinates of the neutral loft in art/sus/head.py, with Y pointing down.
const float UNIT = 0.236 / 559.0;
varying vec3 rest;

float bell(float x) {
	return exp(-x * x);
}

float lip_line(float x) {
	return 480.0 + 2.8 * bell(x / 20.0) + 0.022 * x;
}

void vertex() {
	rest = vec3(VERTEX.x, 1.84 - VERTEX.y, VERTEX.z + 0.012) / UNIT + vec3(0.0, 35.0, 0.0);
	float x = abs(rest.x);
	float y = rest.y;
	float front = smoothstep(56.0, 146.0, rest.z);
	float corner = bell((x - 68.0) / 48.0) * bell((y - 479.0) / 42.0);
	float cheek = bell((x - 96.0) / 49.0) * bell((y - 399.0) / 54.0);
	float orbit = bell((x - 82.0) / 54.0);
	float arch = orbit * bell((y - 261.0) / 28.0);
	float lid = orbit * bell((y - 296.0) / 11.0);
	float squint = orbit * bell((y - 319.0) / 18.0);
	// Part the lips at the natural crease, tapering before the chin hairs.
	float mouth = bell(x / 51.0) * (1.0 - smoothstep(508.0, 559.0, y));
	float lower = mouth * smoothstep(-3.3, 3.3, y - lip_line(rest.x));
	vec3 offset = vec3(0.0);
	offset.x = sign(rest.x) * (smile * (6.0 * corner + 2.1 * cheek) + 1.8 * brow * arch);
	offset.y = smile * (10.8 * corner + 6.2 * cheek + 3.2 * squint) * (1.0 + rest.x * 0.0009);
	offset.y += 8.0 * brow * arch - jaw * 10.5 * lower - blink * 4.3 * lid;
	offset.z = smile * (3.3 * cheek - 2.7 * corner) - jaw * 2.3 * lower + blink * 1.9 * lid;
	VERTEX += offset * UNIT * front;
}

void fragment() {
	float x = abs(rest.x);
	float y = rest.y;
	vec2 uv = UV;
	vec2 lid_uv = UV;
	float lids = 0.0;
	float lash = 0.0;
	float lips = 0.0;
	// The eyes share the skin atlas. Move only the irises; retain the
	// corners and the lower lash line. Respect the slight asymmetry.
	if (rest.z > 65.0 && y > 268.0 && y < 338.0 && x > 26.0 && x < 138.0) {
		float eye = x - 82.0;
		float dy = y - (rest.x > 0.0 ? 306.0 : 303.0);
		float arch = eye * eye * 0.008;
		float aperture = 1.0 - smoothstep(27.0, 44.0, abs(eye));
		float iris = aperture * (1.0 - smoothstep(6.0, 11.0, abs(dy) + arch * 0.7));
		// 3.2 atlas derivatives at the pupil, in UV per loft unit.
		uv -= gaze * vec2(0.00155, 0.00195) * iris;
		float rim = mix(-10.5 + arch, 10.1 - arch * 0.47, blink);
		float distance_to_rim = dy - rim;
		float cover = smoothstep(-30.0, -16.0, dy) * (1.0 - smoothstep(-0.2, 1.8, distance_to_rim));
		lids = aperture * cover * smoothstep(0.0, 0.18, blink);
		lash = aperture * bell(distance_to_rim / 2.15) * smoothstep(0.0, 0.25, blink);
		// Blend colours at the corners, not UVs: interpolating across the
		// closed lid would resample the pupil and leave ghosting.
		float sample_y = clamp(-19.0 + arch * 0.25 + 0.26 * distance_to_rim, -26.0, -17.0);
		lid_uv.y = UV.y - (dy - sample_y) * 0.00197;
	}
	if (rest.z > 100.0 && x < 62.0 && y > 467.0 && y < 506.0) {
		float opening = jaw * 3.0 * (1.0 - smoothstep(11.0, 57.0, x));
		lips = 1.0 - smoothstep(opening * 0.35, opening + 0.65, abs(y - lip_line(rest.x)));
		lips *= smoothstep(0.02, 0.38, opening);
	}
	vec3 skin = texture(skin_map, uv).rgb;
	if (lids > 0.0) {
		skin = mix(skin, texture(skin_map, lid_uv).rgb * 1.13, lids);
	}
	skin = mix(skin, vec3(0.024, 0.010, 0.009), 0.87 * lash);
	skin = mix(skin, vec3(0.036, 0.006, 0.009), lips);
	ALBEDO = skin * COLOR.rgb;
	ROUGHNESS = texture(roughness_map, uv).g * roughness_scale;
	NORMAL_MAP = texture(detail_map, uv).rgb;
	NORMAL_MAP_DEPTH = detail_strength;
}
