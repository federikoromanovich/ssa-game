shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
instance uniform float density = 0.6;
void fragment() {
	vec2 p = (UV - vec2(.5)) * 2.0;
	float r = dot(p,p);
	ALBEDO = vec3(.005, .006, .012);
	ALPHA = density * exp(-3.7*r) * (1.-smoothstep(.65, 1., r));
}
