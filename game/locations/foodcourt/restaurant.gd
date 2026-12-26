extends Node3D
## Ceiling lamps and the soft wash behind the counter.
func _ready() -> void:
	add_child(preload("mall.gd").new())
	for x in [-5.62,-2.62,0.26,2.4]:
		lamp(x,3.012,-3.14,3.15,3.45)
	for x in [-5.74,-1.92,1.62]:
		lamp(x,2.41,-5.42,2.03,3.75)
	for xz in [Vector2(-6.07,.15),Vector2(-6.07,3.54),Vector2(5.9,-1.2),
			   Vector2(5.9,2.1),Vector2(5.9,5.25),Vector2(-2.28,5.16),Vector2(1.78,5.16)]:
		lamp(xz.x,2.28,xz.y,2.05,3.13)
	for x in [-4.3,1.0,5.86]:
		lamp(x,3.92,.17,6.7,6.35,Color(1.0,.925,.842))
	lamp(-1.6,3.52,4.52,4.22,5.43)
	lamp(6.26,3.16,-4.736,3.8,4.37)


func lamp(x: float, y: float, z: float, energy: float, reach: float,
		tint := Color(1,.825,.64)) -> void:
	var glow := OmniLight3D.new()
	glow.position = Vector3(x,y,z)
	glow.light_color = tint
	glow.light_energy = energy
	glow.omni_range = reach
	glow.light_size = .26
	if y > 3.9 and x < 2.0:
		glow.shadow_enabled = true
		glow.shadow_bias = .04
		glow.shadow_normal_bias = .8
		glow.shadow_blur = 2.0
	glow.omni_attenuation = 1.515
	add_child(glow)


# The local pivots are at the base of each skull. The counter worker notices
# the player in front of the till. The guest looks down at the selected dish.
const PIVOTS := [Vector3(0,1.475,.014), Vector3(0,1.606,.015), Vector3(0,1.512,.014)]
@onready var actors: Array[Node3D] = [$Model/Cashier, $Model/Guest, $Model/Visitor]
@onready var faces: Array[Node3D] = [$Model/CashierFace, $Model/GuestFace, $Model/VisitorFace]
var elapsed := 0.0
var attention := 0.0
var glance := 0.0
var visitor_target: Node3D


func _process(delta: float) -> void:
	elapsed = fmod(elapsed+delta,TAU*100.0)
	var view := visitor_target if is_instance_valid(visitor_target) else get_viewport().get_camera_3d()
	if view:
		var visitor := actors[0].to_local(view.global_position)
		var aim := 0.0
		if visitor.z > 0.0:
			aim = 1.0-smoothstep(2.5,4.0,Vector2(visitor.x, visitor.z).length())
		attention = lerpf(attention, aim, 1.0-exp(-4.2*delta))
		var direction := clampf(atan2(visitor.x,visitor.z)-.05,-.21,.21)
		glance = lerpf(glance,direction,1.0-exp(-5.3*delta))
	var yaw := lerpf(.081+.072*sin(elapsed*.92),glance,attention)
	turn(0,yaw,lerpf(.035,-.035,attention)+.019*sin(elapsed*2.35))
	turn(1,.044*sin(elapsed*.89),.044*cos(elapsed*1.43))
	turn(2,-.12+.077*cos(elapsed*1.14),.025+.055*sin(elapsed*.83))


func turn(i: int, yaw: float, pitch: float) -> void:
	var basis_delta := Basis.from_euler(Vector3(pitch,yaw,0.0))
	faces[i].transform = actors[i].transform * Transform3D(basis_delta,PIVOTS[i]-basis_delta*PIVOTS[i])
