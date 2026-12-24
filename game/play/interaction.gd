extends RefCounted
## Each target describes a physical contact, an approach and a facing direction.
## Walk to it with the same collider and gait as in free movement.
enum Stage { FREE, APPROACH, ALIGN, LOWER, SEATED, RISE, HANDLE }
var stage := Stage.FREE
var seats: Array[Marker3D] = []
var doors: Array[Node3D] = []
var focus: Node3D
var caption := ""
var goal := Vector3.ZERO
var facing := Vector3.ZERO
var age := 0.0
var seated := 0.0
var is_door := false
var closing := false
var base := Transform3D.IDENTITY
var requested := false
const GymDoors = preload("gym_doors.gd")
const GRIP := Vector3(-.699,1.04,.067)
const SWEEP := 1.4
var pull := 0.0

func setup(room: Node3D) -> void:
	for bench in room.get_tree().get_nodes_in_group("quay_benches"):
		if room.is_ancestor_of(bench):
			seats.append(bench.get_node("Seat"))
	if room.has_node("Solid/WestSeats"):
		doors = GymDoors.new().setup(room)
		for hinge in doors:
			hinge.set_meta("closed",hinge.global_transform)
		for shape in room.get_node("Solid").get_children():
			if not "Seats" in str(shape.name):
				continue
			var seat := Marker3D.new()
			shape.add_child(seat)
			seat.position.y = .225
			seat.rotation.y = signf(shape.position.x)*PI*.5
			# Avoid the sports bag, bottles and towel.
			if shape.name == &"WestSeats":
				seat.position.z = -.49
			elif shape.name == &"EastSeatsSouth":
				seat.position.z = .32
			seats.append(seat)

func _nearest(pos: Vector3, forward: Vector3) -> void:
	focus = null
	caption = ""
	var best := 1.52
	for seat in seats:
		var local := seat.to_local(pos)
		if local.z > -.32 or absf(local.x) > 1.25:
			continue
		var distance := Vector2(local.x,local.z+.57).length()
		if distance>1.52:
			continue
		distance -= .75*maxf(0.,forward.dot(seat.global_basis.z))
		if distance < best:
			best = distance
			focus = seat
			is_door = false
			caption = "Сесть"

	for hinge in doors:
		var frame: Transform3D = hinge.get_meta("closed")
		var here: Vector3 = frame.affine_inverse()*pos
		if here.z<.03 or here.x>.32:
			continue
		var distance := Vector2(here.x+.72,here.z-.48).length()
		if distance>1.52:
			continue
		distance -= .75*maxf(0.,forward.dot(-frame.basis.z))
		if distance<best:
			best = distance
			focus = hinge
			base = frame
			is_door = true
			closing = not hinge.global_basis.is_equal_approx(frame.basis)
			caption = "Закрыть дверь" if closing else "Открыть дверь"

# Walk the handle along a circular arc. Clear the leaf with a step back,
# then bring the trailing foot around as the shoulder follows the hand.
func _stance(t: float) -> Transform3D:
	var root := Vector3(-.93+.37*t-.095*sin(PI*t),0,.51+.46*t+.172*sin(PI*t))
	return base*Transform3D(Basis(Vector3.UP,PI-.77*t),root)

func _start(motion: RefCounted) -> void:
	if is_door:
		pull = 1. if closing else 0.
		goal = _stance(pull).origin
		facing = _stance(pull).basis.z
		_change(Stage.APPROACH)
		return
	facing = -focus.global_basis.z
	motion.seat_height = focus.global_position.y
	var front := .64 if focus.get_parent().is_in_group("quay_benches") else .51
	motion.seat_depth = front-.066
	goal = focus.global_position+facing*front
	goal.y = 0.
	_change(Stage.APPROACH)

func _change(next: Stage) -> void:
	stage = next
	age = 0.
	caption = "Встать" if next==Stage.SEATED else ""

func steer(actor: CharacterBody3D, delta: float, desired: Vector3) -> Vector3:
	var motion: RefCounted = actor.motion
	var use := requested
	requested = false
	age += delta
	if stage == Stage.FREE:
		_nearest(actor.global_position,actor.model.global_basis.z)
		if not use or not focus:
			return desired
		_start(motion)
	if stage==Stage.APPROACH:
		var offset := goal-actor.global_position
		offset.y = 0.
		if age>3.0:
			_change(Stage.FREE)
		elif offset.length()>.01 or actor.velocity.length()>.14:
			return offset.normalized()*minf(1.38,minf(sqrt(15.*offset.length()),9.*offset.length()))
		else:
			_change(Stage.ALIGN)
	if stage == Stage.ALIGN:
		actor._face(facing,delta)
		if age>.26 and actor.model.basis.z.dot(facing)>.999:
			_change(Stage.HANDLE if is_door else Stage.LOWER)
	elif stage==Stage.LOWER:
		seated = smoothstep(.0,1.14,age)
		if seated>=1.:
			_change(Stage.SEATED)
	elif stage==Stage.SEATED:
		if use or desired.length_squared()>.01:
			_change(Stage.RISE)
	elif stage==Stage.RISE:
		seated = 1.-smoothstep(.0,1.05,age)
		if seated<=0.:
			_change(Stage.FREE)
	elif stage==Stage.HANDLE:
		var arc := smoothstep(.44,1.55,age)
		pull = 1.-arc if closing else arc
		motion.reach = smoothstep(.03,.46,age)*(1.-smoothstep(1.54,1.98,age))
		focus.global_basis = base.basis*Basis(Vector3.UP,pull*SWEEP)
		actor._face(_stance(pull).basis.z,delta)
		if age>=2.:
			_change(Stage.FREE)
		else:
			var correction := _stance(pull).origin-actor.global_position
			correction.y = 0.
			return (correction/delta).limit_length(1.35)
	motion.sit = seated
	return Vector3.ZERO

func contact(actor: CharacterBody3D) -> void:
	var motion: RefCounted = actor.motion
	motion.steps.clear()
	if stage != Stage.HANDLE:
		return
	motion.handle = actor.model.to_local(focus.to_global(GRIP))
	for i in 2:
		var t := smoothstep(.32,1.,pull) if i==0 else smoothstep(.0,.67,pull)
		var shoe := Vector3(.13 if i==0 else -.13, .098, motion.ANKLE[i].z)
		var step: Vector3 = _stance(t)*shoe
		step.y += .079*sin(PI*t)
		motion.steps.append(actor.model.to_local(step))
