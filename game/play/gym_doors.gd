extends RefCounted
## Isolate the right leaves of the three double doors in the existing hall.
## All positions are from art/gym/architecture.py, relative to the jambs.

const CENTRES := [Vector3(-2.18, 0, -5), Vector3(2.18, 0, -5), Vector3(0, 0, 5)]
const FRAME_NAMES := ["Locker", "Storage", "Exit"]
const PIVOT := Vector3(.789, 0, .131)
const RECESS := preload("res://play/door_recess.gdshader")


func setup(hall: Node3D) -> Array[Node3D]:
	var original: MeshInstance3D = hall.get_node("Model/Doors")
	var parts := _separate(original.mesh)
	original.mesh = parts[0]
	var hinges: Array[Node3D] = []
	for i in CENTRES.size():
		var frame := Transform3D(Basis(Vector3.UP, PI if i == 2 else 0.), CENTRES[i])
		# The original full-width collision would mask the moving slab.
		# The hall's north and south wall bodies still bound the alcoves.
		var fixed: CollisionShape3D = hall.get_node("Solid/" + FRAME_NAMES[i])
		var half := BoxShape3D.new()
		half.size = Vector3(.92, 2.2, .16)
		fixed.shape = half
		fixed.position -= frame.basis.x * .46
		var hinge := AnimatableBody3D.new()
		hinge.name = "Hinge%d" % (i + 1)
		# Player and door are advanced together during the physics tick.
		hinge.sync_to_physics = false
		hinge.transform = frame.translated_local(PIVOT)
		hall.add_child(hinge)
		hinges.append(hinge)
		var leaf := MeshInstance3D.new()
		leaf.name = "Leaf"
		leaf.mesh = parts[i + 1]
		leaf.transform = hinge.transform.affine_inverse()
		hinge.add_child(leaf)
		_inside_fittings(hinge, leaf)
		var box := BoxShape3D.new()
		box.size = Vector3(.775, 2.09, .09)
		var collider := CollisionShape3D.new()
		collider.shape = box
		collider.position = Vector3(.395, 1.061, .074) - PIVOT
		hinge.add_child(collider)
		_recess(hall, frame, i)
	return hinges


func _inside_fittings(hinge: Node3D, leaf: MeshInstance3D) -> void:
	# The original hall only needed the outward hardware. Reflect its glass,
	# beading, kick plate and pull across the moving slab's mid-plane.
	var details := ArrayMesh.new()
	for i in leaf.mesh.get_surface_count():
		var material := leaf.mesh.surface_get_material(i)
		if material.resource_name in ["Teal", "Lagoon", "Ochre"]:
			continue
		details.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, leaf.mesh.surface_get_arrays(i))
		details.surface_set_material(details.get_surface_count() - 1, material)
	var inside := MeshInstance3D.new()
	inside.mesh = details
	var mirror := Transform3D(Basis.FLIP_Z, Vector3(0, 0, 2. * (.074 - PIVOT.z)))
	inside.transform = mirror * leaf.transform
	hinge.add_child(inside)


func _separate(source: ArrayMesh) -> Array[ArrayMesh]:
	var parts: Array[ArrayMesh] = [ArrayMesh.new(), ArrayMesh.new(), ArrayMesh.new(), ArrayMesh.new()]
	for i in source.get_surface_count():
		var arrays := source.surface_get_arrays(i)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var material := source.surface_get_material(i)
		var label := material.resource_name
		var faces := [PackedInt32Array(), PackedInt32Array(), PackedInt32Array(), PackedInt32Array()]
		for k in range(0, indices.size(), 3):
			var p := (points[indices[k]] + points[indices[k + 1]] + points[indices[k + 2]]) / 3.
			var door := 2 if p.z > 0 else (0 if p.x < 0 else 1)
			var x: float = (p.x - CENTRES[door].x) * (-1 if door == 2 else 1)
			var part := 0
			# Leave the frame, sill, signs and hinge barrels fixed.
			if x > 0 and x < .79 and p.y < 2.11 and label not in ["Pine", "Shadow"]:
				if not (label == "Zinc" and p.y < .03) and not (label == "Brass" and x > .7):
					part = door + 1
			for corner in 3:
				faces[part].append(indices[k + corner])
		for j in parts.size():
			if faces[j].is_empty():
				continue
			# Reuse UVs, tangents, baked vertex colours and imported materials.
			arrays[Mesh.ARRAY_INDEX] = faces[j]
			var surface := parts[j].get_surface_count()
			parts[j].add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			parts[j].surface_set_material(surface, material)
			parts[j].surface_set_name(surface, label)
	return parts


func _recess(hall: Node3D, frame: Transform3D, index: int) -> void:
	var aperture := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(.778, 2.076)
	aperture.mesh = quad
	aperture.transform = frame.translated_local(Vector3(.395, 1.062, .051))
	aperture.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var material := ShaderMaterial.new()
	material.shader = RECESS
	material.set_shader_parameter("section", index)
	aperture.material_override = material
	hall.add_child(aperture)
