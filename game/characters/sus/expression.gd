extends RefCounted
## Blend shapes and eye pivots are in the GLB. Keep shared resources immutable.

const FACE = preload("res://characters/sus/sus_face.gdshader")
const FEATURES := [&"Eye_L", &"Eye_R", &"Brows", &"Lashes", &"Mouth", &"Hair", &"Frames"]
const CHANNELS := [&"Blink_L", &"Blink_R", &"JawOpen", &"Smile", &"BrowUp"]

var _head: MeshInstance3D
var _parts: Dictionary[Node3D, Transform3D] = {}
var _eyes: Dictionary[Node3D, Transform3D] = {}
var _channels: Dictionary[MeshInstance3D, PackedInt32Array] = {}
var _rng := RandomNumberGenerator.new()
var _blink_in := 1.65
var _look_in := 0.9
var _focus := Vector2.ZERO
var _gaze := Vector2.ZERO
var _effort := 0.0
var _smile := 0.0
var _time := 0.0
var _breath := 0.0


func setup(head: MeshInstance3D) -> void:
	_head = head
	_parts.clear()
	_eyes.clear()
	_channels.clear()
	_bind_shapes(head)
	# Preserve the imported node paths, in particular the player's Frames.
	# Compute local rest transforms once, before the first neck pose.
	for part: MeshInstance3D in head.get_parent().find_children("*", "MeshInstance3D", true, false):
		if part.name not in FEATURES:
			continue
		_bind_shapes(part)
		if part.name == &"Eye_L" or part.name == &"Eye_R":
			_eyes[part] = (part.transform if part.get_parent() == head
				else head.transform.affine_inverse() * part.transform)
		elif part.get_parent() == head.get_parent():
			_parts[part] = head.transform.affine_inverse() * part.transform

	# Forward+ uses native skin scattering from skin_profile.gd.
	if RenderingServer.get_current_rendering_method() != "mobile":
		return
	var original := head.mesh.surface_get_material(0) as BaseMaterial3D
	if original and original.albedo_texture and original.normal_texture and original.roughness_texture:
		var skin := ShaderMaterial.new()
		skin.shader = FACE
		skin.set_shader_parameter("skin_map", original.albedo_texture)
		skin.set_shader_parameter("detail_map", original.normal_texture)
		skin.set_shader_parameter("roughness_map", original.roughness_texture)
		skin.set_shader_parameter("detail_strength", original.normal_scale)
		skin.set_shader_parameter("roughness_scale", original.roughness)
		head.set_surface_override_material(0, skin)


func _bind_shapes(part: MeshInstance3D) -> void:
	if part.get_blend_shape_count() == 0:
		return
	var indices := PackedInt32Array()
	for channel in CHANNELS:
		indices.append(part.find_blend_shape_by_name(channel))
	_channels[part] = indices


## Independent lids, jaw, smile, brow (0–1) and local gaze in degrees.
func pose(left: float, right: float, jaw: float, smile: float, brow: float, gaze: Vector2) -> void:
	var weights := [left, right, jaw, smile, brow]
	for part in _channels:
		var indices := _channels[part]
		for i in indices.size():
			if indices[i] >= 0:
				part.set_blend_shape_value(indices[i], clampf(weights[i], 0.0, 1.0))
	for part in _parts:
		part.transform = _head.transform * _parts[part]
	# Forward is +Z. Rotate at the centre of each globe, never about the neck.
	var rotation := Basis.from_euler(Vector3(-deg_to_rad(gaze.y), deg_to_rad(gaze.x), 0.0))
	for eye in _eyes:
		var local := _eyes[eye]
		local.basis *= rotation
		eye.transform = local if eye.get_parent() == _head else _head.transform * local


func update(delta: float, effort: float, smile: float) -> void:
	# Slow recovery leaves the lips parted for a few breaths after a run.
	_time += delta
	_effort = lerpf(_effort, clampf(effort, 0, 1),
			1.0 - exp(-delta * (2.1 if effort > _effort else 0.68)))
	_smile = lerpf(_smile, clampf(smile, 0, 1), 1.0 - exp(-delta * 3.8))
	_breath += delta * lerpf(1.48, 3.75, _effort)

	# A fast descending lid, brief contact and a slower release.
	_blink_in -= delta
	var closed := smoothstep(0.0, 0.071, -_blink_in) * (1.0 - smoothstep(0.112, 0.24, -_blink_in))
	if _blink_in < -0.24:
		_blink_in = _rng.randf_range(2.2, 5.3)
	_look_in -= delta
	if _look_in <= 0.0:
		_look_in = _rng.randf_range(0.6, 2.45)
		_focus = Vector2(_rng.randf_range(-7.0, 7.0), _rng.randf_range(-2.2, 2.8))
	_gaze = _gaze.lerp(_focus * (1.0 - 0.57 * _effort), 1.0 - exp(-delta * 34.0))

	var brow := 0.08 + 0.06 * sin(_time * 1.05) + 0.04 * sin(_time * 2.43)
	var jaw := 0.50 * _effort * (0.73 + 0.27 * sin(_breath))
	pose(closed, closed, jaw, _smile, brow - 0.13 * _effort + 0.33 * _smile, _gaze)
