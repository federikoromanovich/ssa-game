shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled, cull_disabled;
void vertex() {
	// Keep the warm haze in front of the glass, with soft edges in the distance.
	float dist = length(CAMERA_POSITION_WORLD - MODEL_MATRIX[3].xyz);
	vec3 origin = (VIEW_MATRIX * MODEL_MATRIX[3]).xyz;
	origin -= normalize(origin) * min(dist*.26, .21);
	MODELVIEW_MATRIX = mat4(vec4(1.,0.,0.,0.),vec4(0.,1.,0.,0.),vec4(0.,0.,1.,0.),vec4(origin,1.));
	VERTEX.xy *= 1.0+.026*dist;
}
void fragment() {
	vec2 v = abs(UV-.5)*2.;
	float r = length(v);
	float halo = exp(-7.*r) * 1.68 + exp(-r*r*5.0)*.103;
	float spark = pow(1.-min(v.x,v.y),93.)*exp(-r*4.4);
	ALBEDO = vec3(1.,.303,.047);
	ALPHA = (halo + .35*spark) * (1.-smoothstep(.72,.99,r));
}
