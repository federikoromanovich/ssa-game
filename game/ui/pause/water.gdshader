shader_type canvas_item;
render_mode unshaded;

uniform sampler2D world : hint_screen_texture, repeat_disable, filter_linear;
// Supplied by the pause layer. Holding clock still freezes all movement.
uniform float clock = 0.0;
uniform float amount : hint_range(0.0, 1.0) = 1.0;

float surface_light(vec2 uv, float aspect, float t) {
	// Foreshorten the ripples towards the far edge of the light shaft.
	float depth = 1.0 / (0.42 - uv.y);
	vec2 p = vec2((uv.x - 0.765) * aspect, uv.y * 2.85) * depth;
	float spread = 1.0 - smoothstep(0.04, 1.48, abs(p.x));
	vec2 drift = sin(p.yx * vec2(5.1, 4.3) + vec2(t, -0.5 * t));
	p += 0.12 * drift + 0.058 * sin(p.yx * 15.0 - t);
	float rings = sin(6.2 * length(p) - t * 1.45);
	float glint = rings + 0.65 * sin(p.x * 6.0 + p.y * 4.0 + t * 0.5)
			+ 0.45 * sin(p.x * 10.1 - p.y * 11.7 - t);
	float paint = 0.85 * smoothstep(-0.42, -0.07, glint)
			+ 0.15 * smoothstep(0.64, 0.8, glint);
	return paint * spread * (1.0 - smoothstep(0.19, 0.31, uv.y));
}

void fragment() {
	vec2 uv = SCREEN_UV;
	float aspect = SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x;
	float t = clock * 0.87;
	float top = 1.0 - uv.y;
	vec2 bend = sin(uv.yx * vec2(41.0, 16.0) + vec2(t, -t))
			+ 0.5 * sin(uv.y * 88.0 + uv.x * 22.0 - t);
	vec2 offset = bend * vec2(0.002 / aspect, 0.0014) * (0.3 + top * top);
	vec3 scene = textureLod(world, uv + offset * amount, 0.0).rgb;
	float luminance = dot(scene, vec3(0.21, 0.72, 0.07));

	vec3 sea = mix(vec3(0.0, 0.033, 0.57), vec3(0.01, 0.61, 0.96), top * top);
	// Keep a quiet area behind bright labels, including over sunlit scenes.
	float menu = 1.0 - smoothstep(0.0, 0.39, abs(uv.x - 0.54));
	sea += luminance * vec3(0.10, 0.21, 0.23) * (0.56 + 0.44 * top);
	sea *= 1.0 - 0.26 * menu * smoothstep(0.05, 0.32, uv.y) * top;
	if (uv.y < 0.31) {
		sea = mix(sea, vec3(0.18, 0.98, 1.0), surface_light(uv, aspect, t) * 0.86);
	}
	COLOR = vec4(sea, amount * COLOR.a);
}
