shader_type canvas_item;
render_mode unshaded;

// The three cels share the same 1145 × 1374 canvas. Keep the glasses,
// silhouette and skin outside these soft contours on the original drawing.
uniform sampler2D mid : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D expressive : source_color, filter_linear_mipmap, repeat_disable;
uniform int eyelids = 0;
uniform float lips : hint_range(0.0, 2.0) = 0.0;

float patch(vec2 xy, vec2 center, vec2 radii) {
	vec2 q = abs(xy - center) / radii;
	return 1.0 - smoothstep(0.30, 1.0, dot(q * q, q * q));
}

void fragment() {
	vec2 p = UV / TEXTURE_PIXEL_SIZE;
	vec2 uv_dx = dFdx(UV);
	vec2 uv_dy = dFdy(UV);
	float left_eye = patch(p, vec2(550.0, 429.0), vec2(77.0, 37.0));
	float right_eye = patch(p, vec2(774.0, 421.0), vec2(65.0, 37.0));
	float mouth = patch(p, vec2(675.0, 680.0), vec2(124.0, 83.0));
	float mask = max(left_eye, right_eye);
	vec3 half_cel = texture(mid, UV).rgb;
	vec3 full_cel = texture(expressive, UV).rgb;
	if (eyelids > 0) {
		COLOR.rgb = mix(COLOR.rgb, eyelids == 1 ? half_cel : full_cel, mask);
	}
	if (mouth > 0.0 && lips > 0.0) {
		vec3 pose = half_cel;
		if (lips > 1.0) {
			// The lower lip uncovers the teeth as the jaw drops. Keep the
			// corners anchored and the upper teeth on the stationary layer.
			float open = lips - 1.0;
			float x = (p.x - 677.0) / 86.0;
			float rim = 699.0 - 8.0 * x - 38.0 * x * x;
			float lift = (1.0 - open) * 32.0 * max(0.0, 1.0 - x * x);
			float lower = smoothstep(-3.0, 2.0, p.y - rim + lift);
			vec2 jaw_uv = UV + vec2(0.0, lift * TEXTURE_PIXEL_SIZE.y);
			vec3 jaw = textureGrad(expressive, jaw_uv, uv_dx, uv_dy).rgb;
			pose = mix(half_cel, mix(full_cel, jaw, lower), smoothstep(0.0, 0.5, open));
		}
		COLOR.rgb = mix(COLOR.rgb, pose, mouth * min(lips, 1.0));
	}
}
