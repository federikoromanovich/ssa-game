extends CharacterBody3D

const WALK := 1.55
const RUN := 4.35
const Motion = preload("res://characters/sus/motion.gd")
const Face = preload("res://characters/sus/expression.gd")
const Orbit = preload("res://characters/sus/orbit.gd")
@onready var model: Node3D = $Sus
@onready var head: MeshInstance3D = $Sus/sus_army/Head
@onready var frames: MeshInstance3D = $Sus/sus_army/Frames
@onready var orbit: Orbit = $Orbit

var action := preload("interaction.gd").new()
var contact := preload("contact.gd").new()
var face := Face.new()
var portrait := false
var previous_view := Vector3.ZERO
var framing := 0.0
var motion := Motion.new()
var skin := preload("res://characters/sus/binding.gd").new()

func _ready() -> void:
	face.setup(head)
	contact.setup(model)
	skin.setup($Sus/sus_army/Body)

func place(at: Vector3, yaw: float) -> void:
	portrait = false
	framing = 0.0
	position = at
	velocity = Vector3.ZERO
	orbit.yaw = yaw
	orbit.pitch = -.17
	orbit.distance = 3.65
	model.rotation.y = yaw+PI
	motion = Motion.new()

func _unhandled_key_input(event: InputEvent) -> void:
	if event.pressed and not event.echo and event.physical_keycode==KEY_E:
		action.requested = true

	if event.pressed and not event.echo and event.physical_keycode==KEY_F:
		if portrait:
			_restore_view()
		else:
			previous_view = Vector3(orbit.yaw,orbit.pitch,orbit.distance)
			portrait = true
			framing = .55

func _restore_view() -> void:
	orbit.yaw = previous_view.x
	orbit.pitch = previous_view.y
	orbit.distance = previous_view.z
	portrait = false
	framing = 0.0

func _physics_process(delta: float) -> void:
	var input := Input.get_vector("ui_left","ui_right","ui_up","ui_down")
	if portrait and (input.length_squared()>.01 or action.requested):
		_restore_view()
	if framing>0.0:
		framing = maxf(0.,framing-delta)
		var t := smoothstep(0.,.55,.55-framing)
		orbit.yaw = lerp_angle(previous_view.x,model.rotation.y+.18,t)
		orbit.pitch = lerpf(previous_view.y,-.034,t)
		orbit.distance = lerpf(previous_view.z,.64,t)
	var direction := Basis(Vector3.UP,orbit.yaw)*Vector3(input.x,0,input.y)
	var old_yaw := model.rotation.y
	var old_pos := global_position
	var speed := RUN if Input.is_action_pressed("sprint") else WALK
	var target := action.steer(self,delta,direction*speed)
	if target.length_squared()>.001 and action.stage!=action.Stage.HANDLE:
		_face(target,delta)
		var heading := model.basis.z.dot(target.normalized())
		target *= smoothstep(-.2,.82,heading)
	var flat := Vector3(velocity.x,0,velocity.z)
	var accel := 14. if flat.dot(target)<=.001 else 9.5
	flat = flat.move_toward(target,delta*accel)
	velocity = flat + Vector3.UP*minf(0.,velocity.y)
	if not is_on_floor():
		velocity += get_gravity()*delta
	move_and_slide()
	var travelled := (global_position-old_pos)*Vector3(1,0,1)
	var spin := angle_difference(old_yaw,model.rotation.y)/delta
	action.contact(self)
	motion.advance(delta,travelled.length()/delta if motion.steps.is_empty() else 0.,spin)
	skin.apply(motion.pose, motion.running, motion.reach)
	contact.update(motion)
	head.transform = motion.pose.neck
	frames.transform = motion.pose.neck
	face.update(delta,motion.effort,.14+.43*motion.sit)
	orbit.running = motion.running
	orbit.sitting = motion.sit
	var base := -model.basis.z*motion.seat_depth*motion.sit
	var center: Vector3 = motion.pose.neck*Vector3(0,1.71,.0)
	var offset := model.basis*center-Vector3.UP*(1.71-.39*motion.sit)
	orbit.position = base.lerp(offset,1.-smoothstep(.64,1.85,orbit.distance))

func _face(direction: Vector3, delta: float) -> void:
	model.rotation.y = rotate_toward(model.rotation.y,atan2(direction.x,direction.z),delta*7.7)
