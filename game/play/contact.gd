extends RefCounted
## Fine contact under each boot plus broad occlusion under the body.
var planes: Array[MeshInstance3D] = []

func setup(model: Node3D) -> void:
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://play/contact.gdshader")
	for i in 3:
		var plane := MeshInstance3D.new()
		var mesh := PlaneMesh.new()
		mesh.size = Vector2(1.15,.88) if i==2 else Vector2(.31,.61)
		plane.mesh = mesh
		plane.material_override = mat
		plane.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		model.add_child(plane)
		planes.append(plane)

func update(motion: RefCounted) -> void:
	for i in 2:
		var pose: Transform3D = motion.pose["foot"+motion.SIDES[i]]
		var center: Vector3 = pose*(motion.ANKLE[i]+Vector3(0,-.093,.05))
		planes[i].position = Vector3(center.x,.007,center.z)
		planes[i].set_instance_shader_parameter("density",.66*exp(-maxf(center.y-.006,0.)*15.))
	planes[2].position = Vector3(0,.005,-motion.sit*.23)
	planes[2].set_instance_shader_parameter("density",.32)
