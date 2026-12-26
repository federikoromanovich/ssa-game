extends Node3D
## Coordinates relative to the restaurant floor. The street is one storey below.
const INK = "243440"
const STONE = "dfd6c6"
const OAK = "aa6442"
const GOLD = "edb767"
const LIGHT = "fff0cf"
const GLASS = "75bbd75c"
var materials := {}
var doors: Array[Node3D] = []
var solids := StaticBody3D.new()

func block(p: Vector3, size: Vector3, color: String, solid := false, parent: Node3D = self) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	if not materials.has(color):
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(color)
		if color == GLASS:
			mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		if color == LIGHT:
			mat.emission_enabled = true
			mat.emission = Color(color)
			mat.emission_energy_multiplier = 2
		materials[color] = mat
	mesh.material = materials[color]
	node.mesh = mesh
	parent.add_child(node)
	node.position = p
	if solid:
		barrier(p,size)
	return node

func barrier(p: Vector3, size: Vector3, angle := 0.0, parent: Node3D = solids) -> void:
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	parent.add_child(shape)
	shape.position = p
	shape.rotation.x = angle

func signboard(title: String, p: Vector3, yaw := 0.0, scale_px := .008) -> void:
	var label := Label3D.new()
	label.text = title
	label.font_size = 64
	label.pixel_size = scale_px
	label.modulate = Color(LIGHT)
	label.outline_size = 4
	add_child(label)
	label.position = p
	label.rotation.y = yaw

func gate(y: float,z: float) -> void:
	var sensor := Area3D.new()
	add_child(sensor)
	sensor.position = Vector3(0,y+1.4,z)
	barrier(Vector3.ZERO,Vector3(5,3.2,6),0,sensor)
	for side in [-1,1]:
		var leaf := AnimatableBody3D.new()
		sensor.add_child(leaf)
		leaf.position.x = side*.9
		leaf.set_meta("side",side)
		doors.append(leaf)
		barrier(Vector3.ZERO,Vector3(1.8,2.8,.1),0,leaf)
		block(Vector3.ZERO,Vector3(1.8,2.8,.05),GLASS,false,leaf)
		for edge in [-1,1]:
			block(Vector3(edge*.86,0,0),Vector3(.08,2.8,.12),INK,false,leaf)
		for h in [-1.34,-.32,1.34]:
			block(Vector3(0,h,0),Vector3(1.8,.085,.12),GOLD,false,leaf)
	block(Vector3(0,y+2.94,z),Vector3(7.4,.28,.45),INK)

func _physics_process(delta: float) -> void:
	for leaf in doors:
		var sensor := leaf.get_parent() as Area3D
		var open := false
		for body in sensor.get_overlapping_bodies():
			if body is CharacterBody3D:
				open = true
		leaf.position.x = move_toward(leaf.position.x,float(leaf.get_meta("side"))*(2.72 if open else .9),delta*3.6)

func rail(p: Vector3, span: Vector3, angle := 0.0) -> void:
	var shift := Vector3.UP.rotated(Vector3.RIGHT,angle)
	block(p+shift*.55,span+Vector3(0,1.1,0),GLASS).rotation.x = angle
	block(p+shift*1.1,span+Vector3(.035,.07,.035),GOLD).rotation.x = angle
	barrier(p+shift*.72,span+Vector3(0,1.44,0),angle)

func lamp(p: Vector3) -> void:
	var light := OmniLight3D.new()
	add_child(light)
	light.position = p
	light.light_color = Color("ffe6c7")
	light.omni_range = 10
	light.light_energy = 2.4

func tree(p: Vector3) -> void:
	block(p+Vector3.UP*.33,Vector3(1.2,.66,1.2),STONE,true)
	block(p+Vector3.UP*1.2,Vector3(.18,1.8,.18),OAK)
	for i in range(7):
		var crown := MeshInstance3D.new()
		var sphere := SphereMesh.new()
		sphere.radius = .64
		sphere.height = 1.65
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(["346753","50805b","739460"][i%3])
		sphere.material = mat
		crown.mesh = sphere
		add_child(crown)
		crown.position = p+Vector3(.52*cos(i*2.4),2+i*.12,.52*sin(i*2.4))

func _ready() -> void:
	add_child(solids)
	var cafe := get_parent()
	cafe.get_node("Model/Entry").visible = false
	cafe.get_node("Bounds/Solids/Limit1").disabled = true
	gate(0,7)
	gate(-5,37)
	for side in [-1,1]:
		block(Vector3(side*8.4,2.35,7.18),Vector3(13.2,4.7,.24),OAK,true)
		for i in range(37):
			block(Vector3(side*(2+i*.16),2.3,6.99),Vector3(.055,4.6,.14),INK)
		block(Vector3(side*8.4,-2.5,37),Vector3(13.2,5,.18),GLASS,true)
		block(Vector3(side*10.5,-.2,21),Vector3(9,.4,14),STONE,true)
		rail(Vector3(side*6,0,21),Vector3(.09,0,14))
		rail(Vector3(side*4,0,14),Vector3(4,0,.09))
		rail(Vector3(side*2,0,26),Vector3(.09,0,4))
		rail(Vector3(side*2,-2.5,19),Vector3(.09,0,sqrt(125)),atan(.5))
		for z in [12,30]:
			block(Vector3(side*7.5,-.25,z),Vector3(.85,9.5,.85),STONE,true)
			for y in [-4.7,-.6,4.1]:
				block(Vector3(side*7.5,y,z),Vector3(.94,.13,.94),GOLD)
		for y in [-5,0]:
			for i in range(5):
				shop(side,y,10+i*6,i)
			for z in [11,32]:
				tree(Vector3(side*5,y,z))
				block(Vector3(side*8,y+.23,z+1.4),Vector3(3,.46,.8),OAK,true)
			for z in [10,21,33]:
				lamp(Vector3(side*9,y+3.6,z))
				block(Vector3(side*10,y+4.46,z),Vector3(.18,.06,7),LIGHT)
	block(Vector3(0,3.85,7.15),Vector3(3.65,1.7,.3),INK,true)
	signboard("ТЦ   •   ВЫХОД   ↓",Vector3(0,3.54,6.95),PI,.005)
	signboard("ВКУСНО — И ТОЧКА",Vector3(0,3.55,7.34),0,.005)
	block(Vector3(0,-2.5,7),Vector3(30,5,.2),INK,true)
	block(Vector3(0,-5.2,22),Vector3(30,.4,30),STONE,true)
	block(Vector3(0,-.2,10.6),Vector3(30,.4,6.8),STONE,true)
	block(Vector3(0,-.2,32.5),Vector3(30,.4,9),STONE,true)
	rail(Vector3(0,0,28),Vector3(12,0,.09))
	# A smooth collision plane follows the visible treads.
	for i in range(30):
		block(Vector3(0,-.14-i/6.0,14+(i+.5)/3),Vector3(4,.28,.335),OAK)
		block(Vector3(0,.006-i/6.0,14+(i+1)/3),Vector3(4,.018,.045),LIGHT)
	barrier(Vector3(0,-2.6,18.95),Vector3(4,.224,sqrt(125)),atan(.5))
	block(Vector3(0,-4,17),Vector3(3.96,2,6),INK,true)
	for x in [-10,10]:
		block(Vector3(x,4.76,22),Vector3(10,.32,30),STONE,true)
	block(Vector3(0,4.8,22),Vector3(10,.1,30),GLASS)
	for z in range(7,38,3):
		block(Vector3(0,4.59,z),Vector3(10,.22,.11),INK)
		block(Vector3(0,4.46,z),Vector3(8,.04,.055),LIGHT)
	for z in [10,25,34]:
		lamp(Vector3(0,3.7,z))
		lamp(Vector3(0,-1.5,z))
	street()

func shop(side: int,y: float,z: float,i: int) -> void:
	var accent: String = ["204640","a94b38","304369","714454","97672f"][(i+int(-y)+side+1)%5]
	block(Vector3(side*15,y+2.4,z),Vector3(.3,4.8,6),accent,true)
	block(Vector3(side*12.7,y+1.7,z),Vector3(.08,3.4,6),GLASS,true)
	block(Vector3(side*12.7,y+4,z),Vector3(.3,1.2,6),accent,true)
	signboard(["ЛИНИЯ","КНИГИ","СЕВЕР","АТЛАС","КОФЕ","СТУДИЯ","РИТМ","МОДА","ДОМ","ЛИСТ"][i+int(-y)],Vector3(side*12.52,y+3.94,z),-side*PI/2)
	for j in [-1,0,1]:
		block(Vector3(side*13.8,y+1.7,z+j*2),Vector3(2,.07,1.8),GOLD)
		for k in range(5):
			block(Vector3(side*13.6,y+2,z+j*2+(k-2)*.31),Vector3(.5,.3+.11*k,.25),[STONE,OAK,INK][k%3])
		block(Vector3(side*12.64,y+1.7,z+j*2-1),Vector3(.12,3.4,.07),INK)
	block(Vector3(side*12.48,y+3.38,z),Vector3(.08,.05,5.9),LIGHT)

func street() -> void:
	block(Vector3(0,2.4,37),Vector3(30,4.8,.2),GLASS,true)
	block(Vector3(0,-.95,37),Vector3(3.6,1.9,.26),INK,true)
	signboard("ВЫХОД",Vector3(0,-1.43,36.8),PI)
	block(Vector3(0,.55,37.4),Vector3(30,1.85,.85),INK)
	signboard("Г А Л Е Р Е Я",Vector3(0,.55,37.88),0,.021)
	block(Vector3(0,-1.7,39),Vector3(11,.24,4),OAK,true)
	for x in range(-15,16,2):
		if abs(x)>1:
			block(Vector3(x,0,37.17),Vector3(.16,10,.26),INK)
	for side in [-1,1]:
		block(Vector3(side*23,0,34),Vector3(16,10,6),OAK,true)
		for i in range(28):
			block(Vector3(side*(15+i*.55),0,37.3),Vector3(.22,10,.65),GOLD)
		for x in [6,12,18]:
			tree(Vector3(side*x,-5,43))
			block(Vector3(side*x,-4.75,45),Vector3(3,.5,.75),OAK,true)
		barrier(Vector3(side*21,-3,47),Vector3(.3,5,20))
		lamp(Vector3(side*3,-2.3,39))
	block(Vector3(0,-5.2,47),Vector3(62,.4,20),"959ca1",true)
	for x in range(-30,31,2):
		block(Vector3(x,-4.996,47),Vector3(.025,.01,20),INK)
	for z in range(39,57,2):
		block(Vector3(0,-4.995,z),Vector3(62,.01,.025),INK)
	block(Vector3(0,-5.25,63),Vector3(100,.4,12),"444952",true)
	for x in range(-45,46,5):
		block(Vector3(x,-5.04,63),Vector3(3,.02,.15),LIGHT)
		block(Vector3(x,1,74),Vector3(4.95,14+5*sin(x),9),"7b8994")
	for x in range(-21,22,3):
		block(Vector3(x,-4.5,55),Vector3(.23,1,.23),INK,true)
	barrier(Vector3(0,-3,56),Vector3(44,5,.2))
