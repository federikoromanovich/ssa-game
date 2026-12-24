extends RefCounted
## Face controls for the army Sus 3.2 head. Keep the GLB and shared materials immutable.

const FACE = preload("res://characters/sus/sus_face.gdshader")

var _skin: ShaderMaterial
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
	var original := head.mesh.surface_get_material(0) as BaseMaterial3D
	_skin = ShaderMaterial.new()
	_skin.shader = FACE
	_skin.set_shader_parameter("skin_map", original.albedo_texture)
	_skin.set_shader_parameter("detail_map", original.normal_texture)
	_skin.set_shader_parameter("roughness_map", original.roughness_texture)
	_skin.set_shader_parameter("detail_strength", original.normal_scale)
	_skin.set_shader_parameter("roughness_scale", original.roughness)
	head.set_surface_override_material(0, _skin)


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
		_focus = Vector2(_rng.randf_range(-4.2, 4.2), _rng.randf_range(-1.1, 1.6))
	_gaze = _gaze.lerp(_focus * (1.0 - 0.57 * _effort), 1.0 - exp(-delta * 34.0))

	var brow := 0.12 * sin(_time * 1.05) + 0.07 * sin(_time * 2.43)
	var jaw := (0.03 + _effort * 0.83) * (0.73 + 0.27 * sin(_breath))
	_skin.set_shader_parameter("gaze", _gaze)
	_skin.set_shader_parameter("blink", closed)
	_skin.set_shader_parameter("brow", brow - 0.65 * _effort + 0.37 * _smile)
	_skin.set_shader_parameter("smile", _smile)
	_skin.set_shader_parameter("jaw", jaw)
