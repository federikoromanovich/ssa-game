shader_type spatial;
render_mode cull_disabled;

// Mobile fallback for animated faces. All feature positions and silhouettes
// come from the meshes. Diffusion changes with the actual light direction.
uniform sampler2D skin_map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D detail_map : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D roughness_map : filter_linear_mipmap_anisotropic;
uniform float detail_strength = 0.5;
uniform float roughness_scale = 0.88;

varying float curvature;

void fragment() {
	// Estimate inverse radius (metres^-1) from the geometric normal only.
	// Pores affect the specular response, never the estimate of skin thickness.
	float radius_inv = length(fwidth(NORMAL)) / max(length(fwidth(VERTEX)), 0.00001);
	curvature = smoothstep(13.0, 130.0, radius_inv);
	ALBEDO = texture(skin_map, UV).rgb;
	ROUGHNESS = clamp(texture(roughness_map, UV).g * roughness_scale, 0.25, 1.0);
	SPECULAR = 0.4;
	NORMAL_MAP = texture(detail_map, UV).rgb;
	NORMAL_MAP_DEPTH = detail_strength;
}

void light() {
	if (LIGHT_IS_AREA) {
		DIFFUSE_LIGHT += LIGHT_AREA_DIFFUSE_MULTIPLIER * ATTENUATION * LIGHT_COLOR;
		SPECULAR_LIGHT += LIGHT_AREA_SPECULAR_MULTIPLIER * ATTENUATION * LIGHT_COLOR * SPECULAR_AMOUNT;
	} else {
		float cosine = dot(NORMAL, LIGHT);
		float nl = max(cosine, 0.0);
		vec3 energy = ATTENUATION * LIGHT_COLOR;
		// Energy-normalized diffuse wrap. Red light travels farther through
		// the dermis. Features with a tight radius receive more scattered light.
		vec3 spread = vec3(0.33, 0.14, 0.08) * (0.25 + 0.75 * curvature);
		vec3 wrapped = max(vec3(cosine) + spread, vec3(0.0)) / ((1.0 + spread) * (1.0 + spread));
		vec3 rear = vec3(0.055, 0.012, 0.006) * curvature * max(-cosine, 0.0);
		DIFFUSE_LIGHT += (mix(vec3(nl), wrapped, 0.56) + rear) * energy / PI;

		// The dielectric GGX highlight stays on the surface.
		vec3 h = (LIGHT + VIEW) * inversesqrt(max(2.0 + 2.0 * dot(LIGHT, VIEW), 0.0001));
		float nh = clamp(dot(NORMAL, h), 0.0, 1.0);
		float nv = max(dot(NORMAL, VIEW), 0.001);
		float vh = clamp(dot(VIEW, h), 0.0, 1.0);
		float a = ROUGHNESS * ROUGHNESS;
		float q = nh * nh * (a * a - 1.0) + 1.0;
		float distribution = (a * a) / (PI * q * q);
		float visibility = 0.5 / max(0.0001, mix(2.0 * nl * nv, nl + nv, a));
		float fresnel = mix(0.0256, 1.0, pow(1.0 - vh, 5.0));
		SPECULAR_LIGHT += nl * distribution * visibility * fresnel * energy * SPECULAR_AMOUNT;
	}
}
