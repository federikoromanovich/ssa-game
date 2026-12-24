extends RefCounted
## Model space in metres. +Z forward, +X anatomical left. Poses map the
## original (slightly asymmetric) Sus 3.2 vertices to each animated segment.
const HIP := [Vector3(.100,.942,-.003), Vector3(-.070,.938,-.009)]
const KNEE := [Vector3(.122,.512,.004), Vector3(-.111,.510,.047)]
const ANKLE := [Vector3(.130,.098,-.035), Vector3(-.130,.098,.036)]
const SHOULDER := [Vector3(.200,1.466,-.010), Vector3(-.200,1.466,-.010)]
const ELBOW := [Vector3(.244,1.138,-.024), Vector3(-.226,1.134,-.035)]
const WRIST := [Vector3(.260,.874,.051), Vector3(-.233,.870,.060)]
const HIP_CENTER := Vector3(.015,.94,-.006)
const NECK := Vector3(0,1.563,-.011)
const SIDES := ["_l","_r"]

var pose := {}
var phase := .24
var pivot_phase := 0.
var pivot_weight := 0.
var time := 0.0
var gait := 0.0
var running := 0.0
var effort := 0.0
var turn := 0.0
var breath := 0.0
var reach := 0.0
var handle := Vector3.ZERO
var sit := 0.0
var seat_depth := .55
var seat_height := .46
var steps: Array[Vector3] = []
var last_step := [-1.,-1.]
var last_z := [0.,0.]
var correction := [0.,0.]
var travel := 0.

func _at(pivot: Vector3, dest: Vector3, rot: Basis) -> Transform3D:
	return Transform3D(rot, dest - rot * pivot)

# The bend lies in the plane of the end target and pole. A small allowance
# at full extension prevents the limb flipping at a straight knee or elbow.
func _joint(a: Vector3, b: Vector3, upper: float, lower: float, pole: Vector3) -> Vector3:
	var d := a.direction_to(b)
	var length := clampf(a.distance_to(b), absf(upper-lower)+.001, upper+lower-.00035)
	var along := (upper*upper - lower*lower + length*length) / (2.0*length)
	var radius := sqrt(maxf(0.0,upper*upper-along*along))
	return a + d*along + pole.slide(d).normalized()*radius

func _aim(a: Vector3, b: Vector3, target_a: Vector3, target_b: Vector3) -> Transform3D:
	var rot := Basis(Quaternion(a.direction_to(b), target_a.direction_to(target_b)))
	return _at(a, target_a, rot)

# One cycle is two steps. The contact section travels back at ground speed.
# During swing the heel folds up first, then the knee extends into heel strike.
func _foot(i: int, step: float, stride: float) -> Transform3D:
	var side := 1.0 if i == 0 else -1.0
	var contact := lerpf(.594,.345,running)
	var ahead := lerpf(.345,.34,running)
	var heel := lerpf(-.19,-.045,running)
	var toe := lerpf(.64,1.03,running)
	var z := ahead - step*stride
	var pitch := 0.0
	var lift := 0.0
	var swing := 0.0
	if step < contact:
		var t := step/contact
		pitch = heel*(1.-smoothstep(0.,.21,t)) + toe*smoothstep(.62,1.,t)
	else:
		var t := (step-contact)/(1.-contact)
		swing = sin(PI*t)
		# Cubic recovery with matched velocity at both ends.
		z += stride*smoothstep(0.,1.,t)
		z -= lerpf(.012,.137,running)*swing*swing*sin(TAU*t)
		pitch = lerpf(toe,heel,smoothstep(.19,.89,t)) + lerpf(.13,.25,running)*sin(PI*smoothstep(0.,.49,t))
		lift = swing*swing*lerpf(.093,.305,running)*(1.+.42*cos(PI*t))
	# Integrate the planted shoe by actual floor travel. A changing stride
	# (Shift) must not pull the sole along the ground. Release in swing.
	if gait<.99 or absf(turn)>.15 or step<last_step[i]:
		correction[i] = 0.
		last_step[i] = -1.
	if gait>=.99 and absf(turn)<=.15:
		if last_step[i]>=0. and step<contact:
			correction[i] = clampf(last_z[i]-travel-z,-.14,.14)
		z += correction[i]*(1.-smoothstep(contact,1.,step))
		last_step[i] = step
		last_z[i] = z
	var roll := pitch*gait
	# Rotate around the heel / ball of the foot instead of the ankle.
	var sole := Vector3(0,-.098,.166 if roll > 0 else -.083)
	var offset := sole - Basis(Vector3.RIGHT, roll)*sole
	var rest_z: float = ANKLE[i].z*(1.-sit) + .008*sit
	var x := lerpf(.13,.089,gait)+.043*sit+.018*swing*gait
	var pos := Vector3(side*x, .098+lift*gait, lerpf(rest_z,z,gait)) + offset
	var yaw := -side*.067*gait
	# Short alternating steps keep the heels moving through a standing turn.
	var pivot := sin(pivot_phase)*side
	pos.y += pivot_weight*.063*maxf(0.,pivot)
	pos.z += pivot_weight*.047*pivot*signf(turn)
	yaw += pivot_weight*.25*signf(turn)*pivot
	if not steps.is_empty():
		pos = steps[i]
	return Transform3D(Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,roll), pos)

func _leg(i: int, pelvis: Transform3D, foot: Transform3D) -> void:
	var hip: Vector3 = pelvis * HIP[i]
	var ankle := foot.origin
	var pole := Vector3((1. if i==0 else -1.)*(.06+.19*sit),0,1)
	var knee := _joint(hip,ankle,HIP[i].distance_to(KNEE[i]),KNEE[i].distance_to(ANKLE[i]),pole)
	var suffix: String = SIDES[i]
	pose["thigh"+suffix] = _aim(HIP[i],KNEE[i],hip,knee)
	pose["shin"+suffix] = _aim(KNEE[i],ANKLE[i],knee,ankle)
	pose["foot"+suffix] = _at(ANKLE[i],ankle,foot.basis)

func _arm(i: int, chest: Transform3D, cycle: float) -> void:
	var side := 1.0 if i==0 else -1.0
	var shoulder: Vector3 = chest*SHOULDER[i]
	var swing := cos(cycle-.31)*side
	var back := (.1+.025*sin(breath+side)) + gait*(.06+.39*running+swing*(.31+.22*running))
	var fold := .055+.025*cos(breath+.62) + gait*(.18+1.08*running-.085*swing)
	var upper := Basis.from_euler(Vector3(back,-side*.055*running,side*(.012+.09*running)))
	var lower := Basis(Vector3.UP,-side*(.09*gait+.20*running))*upper*Basis(Vector3.RIGHT,-fold)
	var elbow: Vector3 = shoulder+upper*(ELBOW[i]-SHOULDER[i])
	var wrist: Vector3 = elbow+lower*(WRIST[i]-ELBOW[i])
	var hand := lower * Basis(Vector3.RIGHT,.045*sin(cycle+.8)*side*gait)
	# Support both hands on the thighs. The right hand can also follow
	# an independently moving door handle along its true hinge arc.
	var mix_in := smoothstep(.01,.53,sit)
	var transfer := sin(PI*sit)
	var target := Vector3(side*(.149+.065*transfer),seat_height+.19+.18*transfer, .284-seat_depth*sit+.103*transfer)
	var pole := Vector3(.46*side,-.84,-.73)
	var palm := Basis(Vector3.UP,-.27*side)*Basis(Vector3.BACK,side*1.28)*Basis(Vector3.RIGHT,-1.46)
	if i==1 and reach>0.:
		mix_in = reach
		palm = Basis.from_euler(Vector3(-1.16,.0,.10))
		target = handle - palm*Vector3(.001,-.082,.012)
		pole = Vector3(-.55,-1.,-.75)
	if mix_in>0.:
		var end: Vector3 = shoulder + (target-shoulder).limit_length(.592)
		var bent := _joint(shoulder,end,SHOULDER[i].distance_to(ELBOW[i]),ELBOW[i].distance_to(WRIST[i]),pole)
		var ik_upper := _aim(SHOULDER[i],ELBOW[i],shoulder,bent)
		var ik_lower := _aim(ELBOW[i],WRIST[i],bent,end)
		upper = upper.slerp(ik_upper.basis,mix_in)
		lower = lower.slerp(ik_lower.basis,mix_in)
		hand = hand.slerp(palm,mix_in)
		elbow = shoulder+upper*(ELBOW[i]-SHOULDER[i])
		wrist = elbow+lower*(WRIST[i]-ELBOW[i])
	var suffix: String = SIDES[i]
	pose["arm"+suffix] = _at(SHOULDER[i],shoulder,upper)
	pose["forearm"+suffix] = _at(ELBOW[i],elbow,lower)
	pose["hand"+suffix] = _at(WRIST[i],wrist,hand)

func advance(delta: float, speed: float, angular_speed: float) -> void:
	travel = speed*delta
	time += delta
	turn = lerpf(turn,clampf(angular_speed/6.,-1.,1.),1.-exp(-8.*delta))
	running = move_toward(running,smoothstep(1.7,4.2,speed),delta*3.9)
	effort = move_toward(effort,running,delta*(.64 if running>effort else .135))
	breath += delta*(1.55+2.56*effort)
	var inhale := sin(breath)+.17*sin(2.*breath-.12)
	var moving := smoothstep(.015,1.42,speed)
	gait = move_toward(gait,moving,delta*5.7)
	var pivot_target := smoothstep(.6,4.,absf(angular_speed))*(1.-gait)*(1.-reach)*(1.-sit)
	pivot_weight = move_toward(pivot_weight,pivot_target,delta*9.)
	pivot_phase += delta*(13.+absf(angular_speed))*pivot_weight
	var stride := lerpf(1.51,2.61,running)
	phase = fposmod(phase + maxf(speed/stride,.72*gait)*delta,1.)
	var cycle := phase*TAU
	var left := _foot(0,phase,stride)
	var right := _foot(1,fposmod(phase+.5,1.),stride)
	var weight := sin(.79*time+.29*sin(.45*time))
	var sway := sin(cycle-.24)
	var lateral := lerpf(.024*weight,lerpf(.035,.015,running)*sway,gait)*(1.-sit)
	var bounce := lerpf(-.023*cos(2.*cycle-.31),.049*cos(2.*cycle+.86),running)
	var height := lerpf(.934,.904-.032*running+bounce,gait)
	var hip_yaw := -.108*cos(cycle)*gait + .027*weight*(1.-gait)
	var tilt := -.044*sway*gait-.021*weight*(1.-gait)
	var hip_basis := Basis.from_euler(Vector3(-.06*sit,hip_yaw,tilt))
	var center := Vector3(lateral,height,-seat_depth*sit)
	center.y = lerpf(height,seat_height+.101,sit)
	# Settle the pelvis over the feet if either leg nears full extension.
	for i in 2:
		var foot := left if i==0 else right
		var h: Vector3 = hip_basis*(HIP[i]-HIP_CENTER)
		var d := foot.origin-center-h
		var max_leg: float = HIP[i].distance_to(KNEE[i])+KNEE[i].distance_to(ANKLE[i])-.001
		var ceiling := foot.origin.y-h.y+sqrt(maxf(.01,max_leg*max_leg-d.x*d.x-d.z*d.z))
		center.y = minf(center.y,ceiling)
	var pelvis := _at(HIP_CENTER,center,hip_basis)
	var load_shift := sin(sit*PI)
	var lean := .012+.045*gait+.19*running+.41*load_shift+.125*sit+.21*reach
	var twist := -hip_yaw*.97+.041*turn-.12*reach
	var roll := -.022*weight*(1.-gait)+.04*sway*gait-.145*turn*running
	var torso := Basis.from_euler(Vector3(lean-inhale*.011,twist,roll))
	var chest := _at(HIP_CENTER,center+Vector3.UP*(.0045+.003*effort)*inhale,torso)
	var glance := (.105*sin(.83*time)+.056*sin(1.75*time+.42)+.20*pow(maxf(0.,sin(.64*time)),6.))*(1.-gait)
	var look := Basis.from_euler(Vector3(lean*.24+.024*cos(breath+.41)+.29*reach+.18*load_shift,
		.29*turn+glance*(1.-reach)-.013*cos(cycle)*gait,roll*.43+.019*sin(time*1.17)))
	pose.pelvis = pelvis
	pose.chest = chest
	pose.neck = _at(NECK,chest*NECK,look)
	_leg(0,pelvis,left)
	_leg(1,pelvis,right)
	_arm(0,chest,cycle)
	_arm(1,chest,cycle)
