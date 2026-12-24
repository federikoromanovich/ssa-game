shader_type spatial;
render_mode unshaded, shadows_disabled;
uniform int section;
varying vec3 ray;
varying vec3 origin;

void vertex() {
	origin = VERTEX + vec3(0.0, 1.062, 0.0);
	ray = VERTEX - (inverse(MODELVIEW_MATRIX) * vec4(0.,0.,0.,1.)).xyz;
}

float rect(vec2 p, vec2 radius) {
	vec2 dist = abs(p) - radius;
	return 1. - smoothstep(-.003, .003, max(dist.x, dist.y));
}

float hash(vec2 p) {
	vec3 v = fract(vec3(p.xyx) * vec3(.1031,.103,.0973));
	v += dot(v, v.yzx + 33.33);
	return fract((v.x+v.y)*v.z);
}

vec3 walls(vec2 uv) {
	float y = uv.y;
	vec3 trim = vec3(.087,.156,.159);
	vec3 cream = vec3(.58,.524,.415);
	vec3 wall = y < 1.21 ? vec3(.215,.407,.409) : cream;
	if (y < .12 || abs(y-1.21) < .024) wall = trim;
	if (abs(y-1.169) < .006) wall = cream;
	wall *= .71 + .29 * smoothstep(.0,.32,y);
	return wall;
}

vec3 cupboards(vec2 uv) {
	vec2 p = vec2(mod(uv.x+.205,.41)-.205, uv.y);
	float id = floor(uv.x/.41+.5);
	vec3 enamel = mix(vec3(.064,.154,.172), vec3(.19,.317,.302), hash(vec2(id,float(section))));
	vec3 c = vec3(.031,.041,.045);
	c = mix(c,enamel,rect(p-vec2(0.,1.02),vec2(.198,.91)));
	c += .056*rect(p-vec2(-.19,1.02),vec2(.003,.9));
	float vent = abs(p.y-1.02)-.652;
	if (abs(vent)<.073 && abs(p.x)<.12) c *= mix(.18,1.,smoothstep(.0,.009,abs(mod(vent,.03)-.015)));
	c = mix(c, vec3(.56,.51,.43), rect(p-vec2(0.,1.85),vec2(.048,.019)));
	c = mix(c, vec3(.024), rect(p-vec2(.133,1.004),vec2(.017,.068)));
	c += vec3(.30)*rect(p-vec2(.131,1.016),vec2(.008,.066));
	return c * (.69+.31*smoothstep(.15,1.96,p.y));
}

vec3 equipment(vec2 uv) {
	vec2 p = vec2(mod(uv.x+.155,.31)-.155, mod(uv.y-.06,.37)-.185);
	vec3 c = vec3(.059,.070,.075);
	if (abs(p.y)>.163) c = p.y < 0. ? vec3(.345,.193,.085) : vec3(.087,.043,.018);
	if (p.y<-.12) c *= .70;
	p.y += .038;
	if (length(p)<.12) {
		vec3 n = vec3(p, sqrt(.0144-dot(p,p)))/.12;
		c = uv.y > 1.49 ? vec3(.82,.77,.66) : vec3(.66,.144,.034);
		c *= .27+.56*max(dot(n,normalize(vec3(.44,.67,.59))),0.);
		float seams = min(abs(p.y-.012),min(abs(p.x-.02*p.y),abs(abs(p.x)-.048-.95*p.y*p.y*3.)));
		c *= .18+.82*smoothstep(.001,.005,seams);
	}
	if (abs(mod(uv.x+.62,1.24)-.62)<.021) c = vec3(.15,.168,.17);
	return c;
}

vec3 vestibule(vec2 uv) {
	vec3 c = vec3(.099,.173,.176);
	vec2 p = vec2(abs(uv.x)-.414,uv.y);
	if (abs(p.x)<.372 && p.y<2.1) c *= 1.6;
	if (abs(p.x)<.32 && p.y>.67 && p.y<2.01) {
		c = mix(vec3(1.34,1.47,1.63),vec3(.39,.68,1.2),smoothstep(.72,2.,p.y));
		if (p.y < 1.06) c = mix(vec3(.13,.25,.14), c, smoothstep(.81,1.06,p.y));
		c = mix(c,vec3(.105,.142,.133),rect(vec2(p.x,p.y-1.08),vec2(.33,.041)));
	}
	if (abs(uv.x)<.014 || uv.y<.13) c = vec3(.057);
	if (abs(p.x+.267)<.016 && abs(p.y-1.064)<.164) c = vec3(.48,.34,.15);
	return c;
}

void fragment() {
	// Intersect the actual eye ray with the reveal, then a short corridor.
	// All lengths are in metres. Only the exposed area needs shading.
	vec3 dir = normalize(ray);
	vec3 inv = 1./max(abs(dir),vec3(.00001));
	float edge = (.395 - sign(dir.x)*origin.x)*inv.x;
	float top = (2.12 - origin.y)*inv.y;
	float bottom = origin.y*inv.y;
	float jamb = min(edge, dir.y > 0. ? top : bottom);
	vec3 c;
	if (jamb < .26*inv.z) {
		float d = jamb * abs(dir.z);
		c = vec3(.289,.187,.091)*(.38+.5*smoothstep(.03,.24,d));
		if (d<.024 || abs(d-.2)<.018) c *= .53;
	} else {
		float tx = (1.51-sign(dir.x)*origin.x)*inv.x;
		float ty = dir.y > 0. ? (2.81-origin.y)*inv.y : bottom;
		float tz = 3.42 * inv.z;
		float t = min(tx,min(ty,tz));
		vec3 p = origin + dir*t;
		vec2 uv = vec2(p.x,-p.z);
		float light = .51+.32*exp(-.51*dot(uv-vec2(.0,1.99),uv-vec2(.0,1.99)));
		if (t==ty) {
			vec2 tile = abs(fract(uv/.46)-.5);
			float seam = smoothstep(.487,.499,max(tile.x,tile.y));
			if (dir.y<0.) {
				c = mix(vec3(.20,.182,.153),vec3(.306,.287,.25),hash(floor(uv/.46)));
				c *= 1.-.52*seam;
				c += .16 * exp(-2.7*abs(p.x));
				c *= .55+.45*smoothstep(.0,.36,1.51-abs(p.x));
			} else {
				c = vec3(.66,.62,.56)*(1.-.34*seam);
				c += 2.5 * rect(uv-vec2(0.,1.85),vec2(.68,.162));
			}
		} else if (t==tz) {
			c = walls(p.xy);
			if (section==0 && abs(p.x)<1.02 && p.y<1.967) c = cupboards(p.xy);
			if (section==1 && abs(p.x)<1.25 && p.y<1.923) c = equipment(p.xy);
			if (section==2 && abs(p.x)<.846 && p.y<2.16) c = vestibule(p.xy);
			c *= .5+.5*smoothstep(0.,.39,1.51-abs(p.x));
		} else {
			c = walls(vec2(-p.z,p.y));
			vec2 frame = vec2(-p.z,p.y)-vec2(1.95,1.80);
			c = mix(c,vec3(.16,.095,.044),rect(frame,vec2(.651,.41)));
			if (rect(frame,vec2(.625,.382))>.5) {
				vec2 sheet = vec2(mod(frame.x+.142,.284)-.142,frame.y);
				c = mix(vec3(.238,.129,.072),vec3(.68,.63,.524),rect(sheet,vec2(.12,.188)));
				if (abs(sheet.x)<.08 && abs(sheet.y)<.121) c *= .72+.28*step(.01,mod(sheet.y,.027));
			}
		}
		c *= light*(.97+.06*hash(floor(uv*223.+p.y*211.)));
	}
	ALBEDO = c;
}
