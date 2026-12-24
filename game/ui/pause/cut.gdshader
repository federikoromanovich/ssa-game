shader_type canvas_item;
void fragment() {
	// Restrict the diagonal cut to the portrait texture, leaving particles intact.
	if (TEXTURE_PIXEL_SIZE.x < 0.001 && SCREEN_UV.y < 0.47) {
		float edge = 0.481 - 0.182 * SCREEN_UV.y;
		COLOR.a *= 1.0 - smoothstep(edge-0.001,edge+0.001,SCREEN_UV.x);
	}
}
