extends RefCounted
## Bind Sus 3.2 at runtime. The imported GLB remains usable in static scenes.
## Poses map points in the original (+Z forward) mesh to model space. All bones
## are roots because the animation solver has already composed the hierarchy.

const BONES := [
	"pelvis", "chest", "neck",
	"thigh_l", "shin_l", "foot_l", "arm_l", "forearm_l", "hand_l",
	"thigh_r", "shin_r", "foot_r", "arm_r", "forearm_r", "hand_r",
	"knee_l", "elbow_l", "knee_r", "elbow_r",
	"knuckles_l", "middle_l", "tips_l", "thumb_l",
	"knuckles_r", "middle_r", "tips_r", "thumb_r",
]
const JOINTS := [
	Vector3(.122, .512, .004), Vector3(.244, 1.138, -.024),
	Vector3(-.111, .510, .047), Vector3(-.226, 1.134, -.035),
]
const UPPER := [3, 6, 9, 12]
# Local axes from the little finger to the index finger, including wrist yaw.
const FINGER_AXIS := [Vector3(-.421, 0, .907), Vector3(.238, 0, .971)]
const FINGER_PIVOTS := [
	[Vector3(.257,.781,.062), Vector3(.253,.751,.059), Vector3(.239,.725,.052), Vector3(.237,.837,.078)],
	[Vector3(-.234,.777,.072), Vector3(-.230,.747,.072), Vector3(-.216,.722,.068), Vector3(-.215,.833,.091)],
]
const FLEX := [.74, .83, .46]
static var _mesh: ArrayMesh
var _skeleton: Skeleton3D


func setup(body: MeshInstance3D) -> void:
	_skeleton = Skeleton3D.new()
	_skeleton.name = "SusRig"
	body.add_child(_skeleton)
	var skin := Skin.new()
	for bone in BONES:
		var i := _skeleton.add_bone(bone)
		skin.add_bind(i, Transform3D.IDENTITY)
	if _mesh == null:
		_mesh = _bind_mesh(body.mesh)
	body.mesh = _mesh
	body.skin = skin
	body.skeleton = body.get_path_to(_skeleton)
	body.custom_aabb = AABB(Vector3(-1.1, -.3, -1.35), Vector3(2.2, 2.6, 2.7))


func apply(poses: Dictionary, curl: float = 0.0, grip: float = 0.0) -> void:
	for i in 15:
		_skeleton.set_bone_pose(i, poses.get(BONES[i], Transform3D.IDENTITY))
	# Rotate an extra ring around each hinge to retain volume at deep bends.
	for j in JOINTS.size():
		var a := _skeleton.get_bone_pose(UPPER[j])
		var b := _skeleton.get_bone_pose(UPPER[j] + 1)
		var pivot: Vector3 = JOINTS[j]
		var basis := a.basis.orthonormalized().slerp(b.basis.orthonormalized(), .5)
		var centre := (a * pivot + b * pivot) * .5
		_skeleton.set_bone_pose(15 + j, Transform3D(basis, centre - basis * pivot))
	_curl(0, .73 * curl)
	_curl(1, maxf(.73 * curl, smoothstep(.60, 1.0, grip)))


func _curl(side: int, amount: float) -> void:
	var hand := _skeleton.get_bone_pose(8 if side == 0 else 14)
	var axis: Vector3 = FINGER_AXIS[side].normalized()
	var finger := hand
	var index := 19 + 4 * side
	for j in 3:
		var pivot: Vector3 = FINGER_PIVOTS[side][j]
		var angle: float = FLEX[j] * amount * (-1.0 if side == 0 else 1.0)
		var rotation := Basis(axis, angle)
		finger *= Transform3D(rotation, pivot - rotation * pivot)
		_skeleton.set_bone_pose(index + j, finger)
	var thumb: Vector3 = FINGER_PIVOTS[side][3]
	var opposition := Basis(Vector3.RIGHT, -.23 * amount)
	_skeleton.set_bone_pose(index + 3, hand * Transform3D(opposition, thumb - opposition * thumb))


func _bind_mesh(source: ArrayMesh) -> ArrayMesh:
	var result := ArrayMesh.new()
	for i in source.get_surface_count():
		var arrays := source.surface_get_arrays(i)
		var label := source.surface_get_name(i)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var fabric := label == "Body_Cloth"
		var fingers := label == "Body_ArmsAndHands" or label == "Body_Nails"
		var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV] if fabric else PackedVector2Array()
		var indices := PackedInt32Array()
		var weights := PackedFloat32Array()
		indices.resize(4 * points.size())
		weights.resize(4 * points.size())
		for v in points.size():
			var p := points[v]
			var x := absf(p.x)
			# body.py packs both sleeves into the same material as the jacket
			# and trousers. Use the sleeve pattern UV to disambiguate the
			# 2 mm gap at the inner elbow and underarm.
			var sleeve := x > .193
			if fabric:
				sleeve = x > .14 and (uv[v].x < (.14 if p.x > 0 else -.09))
			if fingers or (p.y > .85 and p.y < 1.319 and sleeve):
				_arm(p, v * 4, indices, weights)
			elif p.y < .906 or label == "Body_Outseam" or (p.y < 1.01 and fabric and uv[v].y < .3):
				_leg(p, v * 4, indices, weights)
			else:
				_jacket(p, v * 4, indices, weights)
		arrays[Mesh.ARRAY_BONES] = indices
		arrays[Mesh.ARRAY_WEIGHTS] = weights
		result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], _lods(source, i))
		result.surface_set_material(i, source.surface_get_material(i))
		result.surface_set_name(i, label)
	return result


func _lods(source: ArrayMesh, surface: int) -> Dictionary:
	var levels := {}
	var data := RenderingServer.mesh_get_surface(source.get_rid(), surface)
	for lod in data.get("lods", []):
		var bytes: PackedByteArray = lod.index_data
		var indices := PackedInt32Array()
		if data.vertex_count > 65536:
			indices = bytes.to_int32_array()
		else:
			indices.resize(bytes.size() >> 1)
			for i in indices.size():
				indices[i] = bytes.decode_u16(2 * i)
		levels[lod.edge_length] = indices
	return levels


func _blend(k: int, ids: PackedInt32Array, w: PackedFloat32Array, a: int, b: int, t: float) -> void:
	ids[k] = a
	ids[k + 1] = b
	w[k] = 1.0 - t
	w[k + 1] = t


func _bend(k: int, ids: PackedInt32Array, w: PackedFloat32Array, upper: int, hinge: int, t: float) -> void:
	# Quadratic weights keep the tangent continuous across the joint.
	ids[k] = upper
	ids[k + 1] = hinge
	ids[k + 2] = upper + 1
	w[k] = (1.0 - t) * (1.0 - t)
	w[k + 1] = 2.0 * t * (1.0 - t)
	w[k + 2] = t * t


func _arm(p: Vector3, k: int, ids: PackedInt32Array, w: PackedFloat32Array) -> void:
	var upper := 6 if p.x > 0 else 12
	if p.y < .836:
		_digits(p, k, ids, w, upper + 2)
	elif p.y < .98:
		_blend(k, ids, w, upper + 2, upper + 1, smoothstep(.838, .902, p.y))
	elif p.y < 1.23:
		var elbow := 16 if p.x > 0 else 18
		var height := 1.138 if p.x > 0 else 1.134
		_bend(k, ids, w, upper, elbow, smoothstep(-.085, .085, height - p.y))
	else:
		var armhole := smoothstep(.105, .243, absf(p.x))
		_blend(k, ids, w, upper, 1, (1.0 - armhole) * smoothstep(1.23, 1.319, p.y))


func _digits(p: Vector3, k: int, ids: PackedInt32Array, w: PackedFloat32Array, hand: int) -> void:
	var side := 0 if p.x > 0 else 1
	var base := 19 + 4 * side
	var axis: Vector3 = FINGER_AXIS[side]
	var relative: Vector3 = p - FINGER_PIVOTS[side][0]
	var depth := axis.dot(relative)
	var across := axis.cross(relative).y * (1 if side == 0 else -1)
	var h := relative.y - .008 * smoothstep(.012, .038, -depth)
	if h > -.024 and depth > .003 and across < -.010:
		var thumb := smoothstep(.003, .023, depth) * smoothstep(.010, .022, -across)
		thumb *= smoothstep(-.024, -.018, h) * (1.0 - smoothstep(.798, .836, p.y))
		var palm := smoothstep(-.014, .012, h)
		_blend(k, ids, w, base, hand, palm)
		w[k] *= 1.0 - thumb
		w[k + 1] *= 1.0 - thumb
		ids[k + 2] = base + 3
		w[k + 2] = thumb
	elif h > -.016:
		_blend(k, ids, w, base, hand, smoothstep(-.014, .012, h))
	elif h > -.043:
		_blend(k, ids, w, base + 1, base, smoothstep(-.042, -.017, h))
	else:
		_blend(k, ids, w, base + 2, base + 1, smoothstep(-.065, -.045, h))


func _jacket(p: Vector3, k: int, ids: PackedInt32Array, w: PackedFloat32Array) -> void:
	if p.y > 1.49 and absf(p.x) < .105:
		var collar := .65 * smoothstep(1.505, 1.598, p.y) * (1.0 - smoothstep(.075, .105, absf(p.x)))
		_blend(k, ids, w, 1, 2, collar)
	elif p.y >= 1.22:
		var armhole := smoothstep(.105, .243, absf(p.x)) * smoothstep(1.22, 1.319, p.y)
		_blend(k, ids, w, 1, 6 if p.x > 0 else 12, armhole)
	elif p.y < .995:
		# Let the jacket hem lift off the thighs as they come forward.
		var hem := .35 * (1.0 - smoothstep(.915, .994, p.y)) * smoothstep(-.05, .09, p.z)
		_hips(p, k, ids, w, hem)
	else:
		_blend(k, ids, w, 0, 1, smoothstep(1.0, 1.22, p.y))


func _leg(p: Vector3, k: int, ids: PackedInt32Array, w: PackedFloat32Array) -> void:
	var thigh := 3 if p.x > 0 else 9
	if p.y < .34:
		_blend(k, ids, w, thigh + 2, thigh + 1, smoothstep(.075, .205, p.y))
	elif p.y < .66:
		var knee := 15 if p.x > 0 else 17
		_bend(k, ids, w, thigh, knee, smoothstep(-.108, .108, .511 - p.y))
	else:
		var t := 1.0 - smoothstep(.792, .989, p.y)
		_hips(p, k, ids, w, t)


func _hips(p: Vector3, k: int, ids: PackedInt32Array, w: PackedFloat32Array, t: float) -> void:
	# Undo the slight yaw and lateral pelvic shift of the original stance
	# before blending across the common inseam.
	var x := p.x - .015 + .038 * p.z
	var left := lerpf(1.0 if x > 0 else 0.0, smoothstep(-.074, .074, x), smoothstep(.665, .825, p.y))
	ids[k] = 0
	ids[k + 1] = 3
	ids[k + 2] = 9
	w[k] = 1.0 - t
	w[k + 1] = t * left
	w[k + 2] = t * (1.0 - left)
